#!/usr/bin/env python3
"""Dependency-free static audit for Android APK split batches.

This tool does not modify or re-sign APKs and does not claim cryptographic
signature verification. Use Android SDK Build Tools (apksigner) for that.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import stat
import struct
import zipfile
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from .apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report, write_report_text
except ImportError:
    from apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report, write_report_text

APK_SIG_MAGIC = b"APK Sig Block 42"
EXPECTED_ELF = {"x86": (1, 3), "x86_64": (2, 62), "armeabi-v7a": (1, 40),
                "arm64-v8a": (2, 183), "riscv64": (2, 243)}
MAX_APK_BYTES = 250 * 1024 * 1024
MAX_ENTRY_BYTES = 100 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED = 500 * 1024 * 1024
MAX_COMPRESSION_RATIO = 250.0
MAX_ZIP_ENTRIES = 25_000
MAX_MANIFEST_BYTES = 16 * 1024 * 1024
MAX_BATCH_APKS = 256
MAX_AXML_STRINGS = 1_000_000
MAX_AXML_ELEMENTS = 100_000


class AuditError(ValueError):
    """Malformed or unsafe APK metadata."""


@dataclass
class Finding:
    level: str
    code: str
    message: str


@dataclass
class ApkResult:
    path: str
    filename: str
    size_bytes: int
    sha256: str
    package: str | None = None
    split: str | None = None
    split_types: str | None = None
    version_code: int | str | None = None
    min_sdk: int | str | None = None
    has_code: bool | None = None
    entry_count: int = 0
    uncompressed_bytes: int = 0
    signing_block_present: bool = False
    signing_block_bytes: int | None = None
    cert_stamp_sha256: str | None = None
    native_abis: list[str] = field(default_factory=list)
    native_library_count: int = 0
    native_libraries: list[dict[str, Any]] = field(default_factory=list)
    resources_arsc_present: bool = False
    zip_integrity: str = "not_checked"
    status: str = "ERROR"
    findings: list[Finding] = field(default_factory=list)

    def add(self, level: str, code: str, message: str) -> None:
        self.findings.append(Finding(level, code, message))
        if level == "ERROR":
            self.status = "ERROR"
        elif level == "WARN" and self.status == "PASS":
            self.status = "WARN"


def _u16(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 2 > len(data):
        raise AuditError("AXML: truncated uint16")
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(data):
        raise AuditError("AXML: truncated uint32")
    return struct.unpack_from("<I", data, offset)[0]


def _decode_length8(data: bytes, offset: int) -> tuple[int, int]:
    if offset >= len(data):
        raise AuditError("AXML: truncated UTF-8 length")
    first = data[offset]
    if first & 0x80:
        if offset + 1 >= len(data):
            raise AuditError("AXML: truncated two-byte UTF-8 length")
        return ((first & 0x7F) << 8) | data[offset + 1], 2
    return first, 1


def _decode_length16(data: bytes, offset: int) -> tuple[int, int]:
    first = _u16(data, offset)
    if first & 0x8000:
        return ((first & 0x7FFF) << 16) | _u16(data, offset + 2), 4
    return first, 2


def _parse_string_pool(data: bytes, offset: int, chunk_size: int) -> list[str]:
    if offset < 0 or chunk_size < 28 or offset + chunk_size > len(data):
        raise AuditError("AXML: string-pool chunk is outside the document")
    header_size = _u16(data, offset + 2)
    if header_size < 28 or header_size > chunk_size:
        raise AuditError("AXML: invalid string-pool header")
    string_count = _u32(data, offset + 8)
    style_count = _u32(data, offset + 12)
    flags = _u32(data, offset + 16)
    strings_start = _u32(data, offset + 20)
    styles_start = _u32(data, offset + 24)
    if string_count > MAX_AXML_STRINGS or style_count > MAX_AXML_STRINGS:
        raise AuditError("AXML: string-pool count exceeds parser safety limit")
    offset_table_end = offset + header_size + (string_count + style_count) * 4
    chunk_end = offset + chunk_size
    if offset_table_end > chunk_end:
        raise AuditError("AXML: string-pool offset table exceeds chunk")
    if strings_start < header_size + (string_count + style_count) * 4 or strings_start > chunk_size:
        raise AuditError("AXML: string-pool stringsStart overlaps its offset table or exceeds chunk")
    if style_count and (styles_start < strings_start or styles_start > chunk_size):
        raise AuditError("AXML: string-pool stylesStart is out of bounds")
    if not style_count and styles_start not in (0, chunk_size):
        raise AuditError("AXML: unexpected stylesStart without styles")
    strings_end = offset + (styles_start if style_count else chunk_size)
    if strings_end < offset + strings_start:
        raise AuditError("AXML: string data has invalid bounds")

    result: list[str] = []
    for index in range(string_count):
        relative = _u32(data, offset + header_size + index * 4)
        position = offset + strings_start + relative
        if position < offset + strings_start or position >= strings_end:
            raise AuditError("AXML: string offset outside string data")
        if flags & 0x100:
            utf16_length, first_size = _decode_length8(data, position)
            position += first_size
            byte_length, second_size = _decode_length8(data, position)
            position += second_size
            end = position + byte_length
            if end >= strings_end or data[end] != 0:
                raise AuditError("AXML: UTF-8 string is truncated or lacks terminator")
            try:
                value = data[position:end].decode("utf-8", errors="strict")
            except UnicodeDecodeError as exc:
                raise AuditError("AXML: invalid UTF-8 string-pool entry") from exc
            if len(value.encode("utf-16le")) // 2 != utf16_length:
                raise AuditError("AXML: UTF-8 string character length does not match header")
        else:
            char_length, length_size = _decode_length16(data, position)
            position += length_size
            end = position + char_length * 2
            if end + 2 > strings_end or data[end:end + 2] != b"\x00\x00":
                raise AuditError("AXML: UTF-16 string is truncated or lacks terminator")
            try:
                value = data[position:end].decode("utf-16le", errors="strict")
            except UnicodeDecodeError as exc:
                raise AuditError("AXML: invalid UTF-16LE string-pool entry") from exc
        result.append(value)
    return result


def parse_binary_manifest(data: bytes) -> list[tuple[str, dict[str, Any]]]:
    """Parse Android binary XML start elements with strict bounds and ambiguity checks."""
    if len(data) < 8 or _u16(data, 0) != 0x0003:
        raise AuditError("AndroidManifest.xml is not Android binary XML")
    declared_size = _u32(data, 4)
    if declared_size != len(data):
        raise AuditError("AXML: declared document size does not match exact entry length")
    document_header_size = _u16(data, 2)
    if document_header_size < 8 or document_header_size > declared_size:
        raise AuditError("AXML: invalid document header size")

    strings: list[str] = []
    elements: list[tuple[str, dict[str, Any]]] = []
    offset = document_header_size
    while offset < declared_size:
        if offset + 8 > declared_size:
            raise AuditError("AXML: truncated chunk header")
        chunk_type = _u16(data, offset)
        header_size = _u16(data, offset + 2)
        chunk_size = _u32(data, offset + 4)
        if header_size < 8 or chunk_size < header_size or offset + chunk_size > declared_size:
            raise AuditError("AXML: malformed chunk boundaries")
        if chunk_type == 0x0001:
            strings = _parse_string_pool(data, offset, chunk_size)
        elif chunk_type == 0x0102:
            ext = offset + header_size
            chunk_end = offset + chunk_size
            if header_size < 16 or ext + 20 > chunk_end:
                raise AuditError("AXML: truncated start-element extension")
            namespace_index = _u32(data, ext)
            name_index = _u32(data, ext + 4)
            if namespace_index != 0xFFFFFFFF and namespace_index >= len(strings):
                raise AuditError("AXML: element namespace index outside string pool")
            if name_index >= len(strings):
                raise AuditError("AXML: element name index outside string pool")
            attr_start = _u16(data, ext + 8)
            attr_size = _u16(data, ext + 10)
            attr_count = _u16(data, ext + 12)
            if attr_start < 20 or attr_size < 20:
                raise AuditError("AXML: invalid attribute table offsets or record size")
            attr_base = ext + attr_start
            attr_end = attr_base + attr_count * attr_size
            if attr_base < ext + 20 or attr_end > chunk_end:
                raise AuditError("AXML: malformed attribute table bounds")
            attrs: dict[str, Any] = {}
            for index in range(attr_count):
                attr = attr_base + index * attr_size
                attr_namespace_index = _u32(data, attr)
                attr_name_index = _u32(data, attr + 4)
                raw_index = _u32(data, attr + 8)
                value_size = _u16(data, attr + 12)
                reserved = data[attr + 14]
                value_type = data[attr + 15]
                if attr_namespace_index != 0xFFFFFFFF and attr_namespace_index >= len(strings):
                    raise AuditError("AXML: attribute namespace index outside string pool")
                if reserved != 0:
                    raise AuditError("AXML: attribute typed value reserved byte is non-zero")
                value_data = _u32(data, attr + 16)
                if value_size != 8:
                    raise AuditError("AXML: typed attribute value size must be exactly eight bytes")
                if attr_name_index >= len(strings):
                    raise AuditError("AXML: attribute name index outside string pool")
                attribute_name = strings[attr_name_index]
                if not attribute_name or attribute_name in attrs:
                    raise AuditError(f"AXML: duplicate or empty attribute name: {attribute_name!r}")
                if raw_index != 0xFFFFFFFF:
                    if raw_index >= len(strings):
                        raise AuditError("AXML: raw value index outside string pool")
                    value: Any = strings[raw_index]
                elif value_type == 0x03:
                    if value_data >= len(strings):
                        raise AuditError("AXML: typed string index outside string pool")
                    value = strings[value_data]
                elif value_type == 0x10:
                    value = value_data
                elif value_type == 0x11:
                    value = hex(value_data)
                elif value_type == 0x12:
                    if value_data not in (0, 1, 0xFFFFFFFF):
                        raise AuditError("AXML: invalid boolean typed value")
                    value = bool(value_data)
                else:
                    value = {"type": value_type, "data": value_data}
                attrs[attribute_name] = value
            elements.append((strings[name_index], attrs))
            if len(elements) > MAX_AXML_ELEMENTS:
                raise AuditError("AXML: element count exceeds parser safety limit")
        offset += chunk_size
    if offset != declared_size:
        raise AuditError("AXML: chunks do not end at declared document size")
    return elements

def _read_apk_file_no_follow(path: Path) -> bytes:
    path = Path(path)
    if not path.name or path.name in (".", ".."):
        raise AuditError("APK path must identify a regular file.")
    try:
        parent_fd = _open_directory_chain(path.parent)
    except (OSError, StampCertificateError) as exc:
        raise AuditError(str(exc)) from exc
    try:
        try:
            payload = _read_regular_at(parent_fd, path.name, MAX_APK_BYTES)
        except StampCertificateError as exc:
            raise AuditError(str(exc)) from exc
    finally:
        os.close(parent_fd)
    if not payload:
        raise AuditError("APK file is empty.")
    return payload


def _safe_markdown(value: object) -> str:
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _signing_block(data: bytes, cd_offset: int) -> tuple[bool, int | None]:
    magic_start = cd_offset - len(APK_SIG_MAGIC)
    size_offset = magic_start - 8
    if size_offset < 8 or data[magic_start:cd_offset] != APK_SIG_MAGIC:
        return False, None
    trailing_size = struct.unpack_from("<Q", data, size_offset)[0]
    start = cd_offset - trailing_size - 8
    if start < 0 or start + 8 > size_offset:
        raise AuditError("APK signing block has invalid bounds")
    if struct.unpack_from("<Q", data, start)[0] != trailing_size:
        raise AuditError("APK signing block size fields do not match")
    return True, trailing_size + 8


def _parse_elf(data: bytes, abi: str, path: str) -> dict[str, Any]:
    """Parse ELF headers, load/dynamic segments and linker hardening metadata."""
    if len(data) < 16 or data[:4] != b"\x7fELF":
        raise AuditError(f"{path}: missing or truncated ELF identification")
    elf_class, encoding, ident_version = data[4], data[5], data[6]
    if elf_class not in (1, 2) or encoding not in (1, 2) or ident_version != 1:
        raise AuditError(f"{path}: invalid ELF class, byte order or identification version")
    endian = "<" if encoding == 1 else ">"
    is_64 = elf_class == 2
    expected_header_size = 64 if is_64 else 52
    expected_phentsize = 56 if is_64 else 32
    if len(data) < expected_header_size:
        raise AuditError(f"{path}: truncated ELF{64 if is_64 else 32} header")

    header_format = endian + ("HHIQQQIHHHHHH" if is_64 else "HHIIIIIHHHHHH")
    (
        elf_type, machine, version, _entry, phoff, _shoff, elf_flags,
        ehsize, phentsize, phnum, _shentsize, _shnum, _shstrndx,
    ) = struct.unpack_from(header_format, data, 16)

    if elf_type != 3:
        raise AuditError(f"{path}: native shared library must use ET_DYN, got e_type={elf_type}")
    if version != 1 or ehsize != expected_header_size:
        raise AuditError(f"{path}: invalid ELF header version or e_ehsize")
    if phnum == 0 or phnum == 0xFFFF:
        raise AuditError(f"{path}: missing or extended program-header count is unsupported")
    if phentsize != expected_phentsize:
        raise AuditError(f"{path}: invalid program-header entry size {phentsize}")
    if phnum > 4096 or phoff > len(data) or phoff + phnum * phentsize > len(data):
        raise AuditError(f"{path}: program-header table is outside ELF file bounds")

    expected = EXPECTED_ELF.get(abi)
    if expected and (elf_class, machine) != expected:
        raise AuditError(
            f"{path}: ELF ABI mismatch: got {elf_class}/{machine}, expected {expected}"
        )

    program_headers: list[dict[str, int]] = []
    for index in range(phnum):
        offset = phoff + index * phentsize
        if is_64:
            p_type, p_flags, p_offset, p_vaddr, _paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
                endian + "IIQQQQQQ", data, offset
            )
        else:
            p_type, p_offset, p_vaddr, _paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from(
                endian + "IIIIIIII", data, offset
            )
        if p_filesz > p_memsz:
            raise AuditError(f"{path}: program header {index} has p_filesz greater than p_memsz")
        if p_offset > len(data) or p_offset + p_filesz > len(data):
            raise AuditError(f"{path}: program header {index} file range is outside ELF bounds")
        if p_align not in (0, 1):
            if p_align & (p_align - 1):
                raise AuditError(f"{path}: program header {index} alignment is not a power of two")
            if (p_vaddr - p_offset) % p_align:
                raise AuditError(f"{path}: program header {index} virtual/file alignment is inconsistent")
        program_headers.append({
            "type": p_type, "offset": p_offset, "vaddr": p_vaddr,
            "filesz": p_filesz, "memsz": p_memsz, "flags": p_flags, "align": p_align,
        })

    PT_LOAD = 1
    PT_DYNAMIC = 2
    PT_INTERP = 3
    PT_GNU_STACK = 0x6474E551
    PT_GNU_RELRO = 0x6474E552
    PF_X, PF_W = 0x1, 0x2

    load_segments = [item for item in program_headers if item["type"] == PT_LOAD]
    dynamic_segments = [item for item in program_headers if item["type"] == PT_DYNAMIC]
    stack_segments = [item for item in program_headers if item["type"] == PT_GNU_STACK]
    relro_segments = [item for item in program_headers if item["type"] == PT_GNU_RELRO]
    if not load_segments:
        raise AuditError(f"{path}: ELF has no PT_LOAD segment")
    if len(dynamic_segments) != 1 or dynamic_segments[0]["filesz"] == 0:
        raise AuditError(f"{path}: ELF must contain exactly one non-empty PT_DYNAMIC segment")
    if len(stack_segments) > 1:
        raise AuditError(f"{path}: ELF has multiple PT_GNU_STACK segments")

    writable_executable = any(
        item["flags"] & PF_W and item["flags"] & PF_X for item in load_segments
    )

    dynamic = dynamic_segments[0]
    dynamic_entry_size = 16 if is_64 else 8
    if dynamic["filesz"] % dynamic_entry_size:
        raise AuditError(f"{path}: PT_DYNAMIC size is not a whole number of entries")
    if dynamic["filesz"] // dynamic_entry_size > 65_536:
        raise AuditError(f"{path}: PT_DYNAMIC entry count exceeds parser safety limit")

    tags: dict[int, list[int]] = {}
    null_terminated = False
    for cursor in range(dynamic["offset"], dynamic["offset"] + dynamic["filesz"], dynamic_entry_size):
        if is_64:
            tag, value = struct.unpack_from(endian + "qQ", data, cursor)
        else:
            tag, value = struct.unpack_from(endian + "iI", data, cursor)
        if tag == 0:
            null_terminated = True
            break
        tags.setdefault(tag, []).append(value)
    if not null_terminated:
        raise AuditError(f"{path}: PT_DYNAMIC has no DT_NULL terminator")

    def singleton(tag: int, label: str, *, required: bool = False) -> int | None:
        values = tags.get(tag, [])
        if len(values) > 1 and len(set(values)) != 1:
            raise AuditError(f"{path}: conflicting duplicate {label} dynamic tags")
        if not values:
            if required:
                raise AuditError(f"{path}: missing required {label} dynamic tag")
            return None
        return values[0]

    strtab_address = singleton(5, "DT_STRTAB", required=True)
    strtab_size = singleton(10, "DT_STRSZ", required=True)
    if strtab_address is None or strtab_size is None or strtab_size < 1 or strtab_size > 16 * 1024 * 1024:
        raise AuditError(f"{path}: invalid DT_STRTAB/DT_STRSZ values")

    strtab_offset = None
    for segment in load_segments:
        start, end = segment["vaddr"], segment["vaddr"] + segment["filesz"]
        if strtab_address >= start and strtab_address + strtab_size <= end:
            strtab_offset = segment["offset"] + (strtab_address - start)
            break
    if strtab_offset is None or strtab_offset + strtab_size > len(data):
        raise AuditError(f"{path}: dynamic string table is not backed by a PT_LOAD file range")
    string_table = data[strtab_offset:strtab_offset + strtab_size]
    if not string_table or string_table[0] != 0:
        raise AuditError(f"{path}: dynamic string table must start with an empty string")

    def dynamic_string(index: int, label: str) -> str:
        if index < 0 or index >= len(string_table):
            raise AuditError(f"{path}: {label} string offset is outside DT_STRTAB")
        end = string_table.find(b"\x00", index)
        if end < 0 or end - index > 4096:
            raise AuditError(f"{path}: {label} string is unterminated or too long")
        try:
            return string_table[index:end].decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise AuditError(f"{path}: {label} is not valid UTF-8") from exc

    needed = [dynamic_string(index, "DT_NEEDED") for index in tags.get(1, [])]
    soname_index = singleton(14, "DT_SONAME")
    rpath_index = singleton(15, "DT_RPATH")
    runpath_index = singleton(29, "DT_RUNPATH")
    soname = dynamic_string(soname_index, "DT_SONAME") if soname_index is not None else None
    rpath = dynamic_string(rpath_index, "DT_RPATH") if rpath_index is not None else None
    runpath = dynamic_string(runpath_index, "DT_RUNPATH") if runpath_index is not None else None

    dt_flags = singleton(30, "DT_FLAGS") or 0
    dt_flags_1 = singleton(0x6FFFFFFB, "DT_FLAGS_1") or 0
    bind_now = (
        24 in tags
        or bool(dt_flags & 0x8)
        or bool(dt_flags_1 & 0x1)
    )
    text_relocations = 22 in tags or bool(dt_flags & 0x4)
    non_executable_stack = bool(stack_segments) and not bool(stack_segments[0]["flags"] & PF_X)
    gnu_relro = any(item["memsz"] > 0 for item in relro_segments)

    return {
        "path": path,
        "size_bytes": len(data),
        "elf_class": 64 if is_64 else 32,
        "machine": machine,
        "abi": abi,
        "elf_type": "ET_DYN",
        "elf_header_size": ehsize,
        "program_header_count": phnum,
        "load_segment_count": len(load_segments),
        "dynamic_entry_count": sum(len(values) for values in tags.values()),
        "soname": soname,
        "needed": needed,
        "gnu_relro": gnu_relro,
        "non_executable_stack": non_executable_stack,
        "bind_now": bind_now,
        "text_relocations": text_relocations,
        "writable_executable_load_segment": writable_executable,
        "rpath": rpath,
        "runpath": runpath,
        "has_pt_interp": any(item["type"] == PT_INTERP for item in program_headers),
    }

def _manifest_summary(data: bytes) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for name, attrs in parse_binary_manifest(data):
        grouped.setdefault(name, []).append(attrs)
    if len(grouped.get("manifest", [])) != 1:
        raise AuditError("AndroidManifest.xml must contain exactly one manifest root element")
    if len(grouped.get("application", [])) != 1:
        raise AuditError("AndroidManifest.xml must contain exactly one application element")
    if len(grouped.get("uses-sdk", [])) > 1:
        raise AuditError("AndroidManifest.xml contains duplicate uses-sdk elements")
    root = grouped["manifest"][0]
    sdk, app = (grouped.get("uses-sdk") or [{}])[0], grouped["application"][0]
    return {"package": root.get("package"), "split": root.get("split"),
            "split_types": root.get("splitTypes"), "version_code": root.get("versionCode"),
            "min_sdk": sdk.get("minSdkVersion"), "has_code": app.get("hasCode")}


def audit_apk(path: Path) -> ApkResult:
    path = Path(path)
    try:
        raw = _read_apk_file_no_follow(path)
    except AuditError as exc:
        result = ApkResult(path=str(path), filename=path.name, size_bytes=0,
                           sha256="", status="ERROR")
        result.add("ERROR", "apk_open_failed", str(exc))
        return result

    size = len(raw)
    result = ApkResult(path=path.name, filename=path.name, size_bytes=size,
                       sha256=hashlib.sha256(raw).hexdigest(), status="PASS")
    if size > MAX_APK_BYTES:
        result.add("ERROR", "apk_too_large", "APK exceeds size safety limit")
        return result

    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            infos = archive.infolist()
            result.entry_count = len(infos)
            if len(infos) > MAX_ZIP_ENTRIES:
                result.add("ERROR", "zip_entry_count_limit",
                           f"ZIP contains {len(infos)} entries; limit is {MAX_ZIP_ENTRIES}")
                return result
            names = [entry.filename for entry in infos]
            duplicate_names = {name for name, count in Counter(names).items() if count > 1}
            if duplicate_names:
                result.add("ERROR", "duplicate_zip_entries",
                           f"Duplicate ZIP paths: {sorted(duplicate_names)[:5]}")
            info_by_name = {}
            unsafe_entries = set()
            total = sum(max(0, info.file_size) for info in infos)
            per_entry_safe = all(
                info.file_size >= 0 and info.compress_size >= 0
                and info.file_size <= MAX_ENTRY_BYTES
                and (info.compress_size > 0 or info.file_size == 0)
                and not (info.flag_bits & 1)
                for info in infos
            )
            expansion_safe = total <= MAX_TOTAL_UNCOMPRESSED and per_entry_safe
            result.uncompressed_bytes = total
            if total > MAX_TOTAL_UNCOMPRESSED:
                result.add("ERROR", "archive_too_large",
                           "Uncompressed archive exceeds safety limit; content inspection skipped")
            if not per_entry_safe:
                result.add("ERROR", "entry_safety_limit",
                           "At least one ZIP entry has invalid size, compression metadata or encryption")
            for info in infos:
                name = info.filename
                raw_parts = name.split("/")
                parts = raw_parts[:-1] if info.is_dir() and raw_parts[-1] == "" else raw_parts
                member = PurePosixPath(name)
                unsafe = (
                    not name or name.startswith("/") or "\\" in name or "\x00" in name
                    or ":" in (parts[0] if parts else "")
                    or any(part in ("", ".", "..") for part in parts)
                    or member.is_absolute()
                )
                if unsafe:
                    unsafe_entries.add(name)
                    result.add("ERROR", "unsafe_zip_path", f"Unsafe ZIP path: {name}")
                unix_mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(unix_mode):
                    unsafe_entries.add(name)
                    result.add("ERROR", "zip_symlink_entry",
                               f"Symbolic-link ZIP entry is not accepted: {name}")
                if info.flag_bits & 1:
                    unsafe_entries.add(name)
                    result.add("ERROR", "encrypted_entry", f"Encrypted ZIP entry: {name}")
                if info.file_size < 0 or info.compress_size < 0 or info.file_size > MAX_ENTRY_BYTES:
                    result.add("ERROR", "entry_too_large", f"Entry size invalid or too large: {name}")
                if info.compress_size == 0 and info.file_size:
                    result.add("ERROR", "invalid_compression_size", f"Invalid compressed size: {name}")
                elif info.compress_size > 0 and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                    result.add("WARN", "high_compression_ratio", f"High compression ratio: {name}")
                info_by_name.setdefault(name, info)

            if expansion_safe:
                bad_entry = archive.testzip()
                if bad_entry:
                    result.add("ERROR", "zip_crc_failure", f"CRC failure in {bad_entry}")
                else:
                    result.zip_integrity = "ok"
            else:
                result.zip_integrity = "not_checked_expansion_limit"

            manifest_info = info_by_name.get("AndroidManifest.xml")
            if manifest_info is None:
                result.add("ERROR", "manifest_missing", "AndroidManifest.xml is missing")
            elif "AndroidManifest.xml" in duplicate_names:
                result.add("ERROR", "manifest_duplicate", "Duplicate AndroidManifest.xml entries are ambiguous")
            elif "AndroidManifest.xml" in unsafe_entries:
                result.add("ERROR", "manifest_entry_unsafe", "AndroidManifest.xml is unsafe, encrypted or a symlink")
            elif manifest_info.file_size > MAX_MANIFEST_BYTES:
                result.add("ERROR", "manifest_size_limit", "AndroidManifest.xml exceeds the parsing size limit")
            elif not expansion_safe:
                result.add("WARN", "manifest_parse_skipped_expansion_limit",
                           "Manifest parsing skipped because archive entry limits failed")
            else:
                meta = _manifest_summary(archive.read(manifest_info))
                result.package, result.split, result.split_types = meta["package"], meta["split"], meta["split_types"]
                result.version_code, result.min_sdk, result.has_code = meta["version_code"], meta["min_sdk"], meta["has_code"]
                if path.name == "base.apk":
                    if result.split:
                        result.add("ERROR", "base_manifest_has_split_id",
                                   "base.apk must not declare a split identity")
                    else:
                        result.split = "base"
                if not result.package or result.version_code is None:
                    result.add("ERROR", "manifest_identity_incomplete",
                               "Manifest lacks package or versionCode")
                if path.name != "base.apk" and not result.split:
                    result.add("ERROR", "split_manifest_incomplete",
                               "Non-base APK manifest lacks split identity")
            result.resources_arsc_present = "resources.arsc" in info_by_name
            if "resources.arsc" in duplicate_names or "resources.arsc" in unsafe_entries:
                result.add("ERROR", "resource_table_ambiguous",
                           "resources.arsc has duplicate or unsafe ZIP entries")

            stamp_info = info_by_name.get("stamp-cert-sha256")
            if stamp_info is None:
                result.add("WARN", "cert_stamp_missing", "stamp-cert-sha256 is absent")
            elif "stamp-cert-sha256" in duplicate_names:
                result.add("ERROR", "cert_stamp_duplicate", "Duplicate stamp-cert-sha256 entries are ambiguous")
            elif "stamp-cert-sha256" in unsafe_entries:
                result.add("ERROR", "cert_stamp_unsafe", "stamp-cert-sha256 is unsafe, encrypted or a symlink")
            elif stamp_info.file_size != 32:
                result.add("ERROR", "cert_stamp_invalid_length",
                           f"Certificate stamp length is {stamp_info.file_size}, expected 32")
            elif not expansion_safe:
                result.add("WARN", "cert_stamp_skipped_expansion_limit",
                           "Certificate stamp read skipped because archive entry limits failed")
            else:
                result.cert_stamp_sha256 = archive.read(stamp_info).hex()

            native_infos = [
                info for info in infos
                if info.filename.startswith("lib/") and info.filename.endswith(".so")
            ]
            native_names = [info.filename for info in native_infos]
            result.native_abis = sorted({
                name.split("/", 2)[1] for name in native_names if len(name.split("/")) >= 3
            })
            result.native_library_count = len(native_infos)
            for info in native_infos:
                name = info.filename
                parts = name.split("/")
                if name in unsafe_entries or name in duplicate_names or len(parts) != 3 or parts[0] != "lib":
                    result.add("ERROR", "native_path_invalid", f"Unexpected, ambiguous or unsafe native path: {name}")
                    continue
                if not expansion_safe:
                    result.add("WARN", "native_parse_skipped_expansion_limit",
                               f"ELF inspection skipped because archive entry limits failed: {name}")
                    continue
                try:
                    library = _parse_elf(archive.read(info), parts[1], name)
                    result.native_libraries.append(library)
                    if library["writable_executable_load_segment"]:
                        result.add("ERROR", "elf_writable_executable_segment",
                                   f"{name}: writable and executable PT_LOAD segment detected")
                    if not library["non_executable_stack"]:
                        result.add("WARN", "elf_executable_or_missing_stack_guard",
                                   f"{name}: PT_GNU_STACK is missing or executable")
                    if not library["gnu_relro"]:
                        result.add("WARN", "elf_gnu_relro_missing",
                                   f"{name}: PT_GNU_RELRO is missing or empty")
                    if not library["bind_now"]:
                        result.add("WARN", "elf_bind_now_missing",
                                   f"{name}: immediate symbol binding (BIND_NOW) is not enabled")
                    if library["text_relocations"]:
                        result.add("WARN", "elf_text_relocations",
                                   f"{name}: DT_TEXTREL is present")
                    if library["rpath"] or library["runpath"]:
                        result.add("WARN", "elf_dynamic_search_path",
                                   f"{name}: DT_RPATH/DT_RUNPATH is present")
                    if not library["soname"]:
                        result.add("WARN", "elf_soname_missing",
                                   f"{name}: DT_SONAME is absent")
                except AuditError as exc:
                    result.add("ERROR", "elf_invalid", str(exc))
            if result.has_code is False and any(name.endswith(".dex") for name in names):
                result.add("WARN", "dex_in_code_free_split", "hasCode=false split contains DEX")
            if result.split and path.name.startswith("split_config."):
                suffix = path.stem.removeprefix("split_config.")
                expected_split = f"config.{suffix}"
                if result.split != expected_split:
                    result.add("WARN", "filename_split_mismatch",
                               f"Filename implies {expected_split}, manifest says {result.split}")

            result.signing_block_present, result.signing_block_bytes = _signing_block(raw, archive.start_dir)
            if not result.signing_block_present:
                result.add("WARN", "signing_block_missing", "APK v2/v3 signing block was not detected")
            if result.status == "PASS":
                result.add("INFO", "apk_valid", "ZIP and static APK structure validated")
    except (zipfile.BadZipFile, OSError, struct.error, UnicodeError, AuditError,
            RuntimeError, ValueError, StampCertificateError) as exc:
        result.add("ERROR", "apk_parse_error", str(exc))
    return result

def audit_batch(paths: list[Path]) -> dict[str, Any]:
    normalized_paths = [Path(path) for path in paths]
    if not normalized_paths or len(normalized_paths) > MAX_BATCH_APKS:
        reason = "empty_apk_batch" if not normalized_paths else "apk_batch_limit"
        message = "At least one APK path is required." if not normalized_paths else f"APK batch exceeds the {MAX_BATCH_APKS}-file limit."
        return {
            "schema_version": 1,
            "summary": {
                "file_count": 0, "files_pass": 0, "files_warn": 0, "files_error": 0,
                "packages": [], "version_codes": [], "min_sdk_versions": [],
                "certificate_stamp_sha256": [], "split_names": [], "native_abis": [],
                "x86_x86_64_library_sets_match": None,
                "native_abi_library_sets_match": None,
                "native_hardening": {
                    "libraries_inspected": 0, "gnu_relro_enabled": 0,
                    "non_executable_stack": 0, "bind_now_enabled": 0,
                    "writable_executable_segments": 0, "text_relocations": 0,
                    "soname_present": 0, "libraries_with_rpath_or_runpath": 0,
                },
                "batch_status": "INCOMPLETE",
            },
            "group_findings": [asdict(Finding("ERROR", reason, message))],
            "files": [],
        }
    results = [audit_apk(path) for path in normalized_paths]
    input_names = [path.name.casefold() for path in normalized_paths]
    duplicate_input_names = len(input_names) != len(set(input_names))
    packages = sorted({r.package for r in results if r.package})
    versions = sorted({str(r.version_code) for r in results if r.version_code is not None})
    sdks = sorted({str(r.min_sdk) for r in results if r.min_sdk is not None})
    stamps = sorted({r.cert_stamp_sha256 for r in results if r.cert_stamp_sha256})
    splits = sorted({r.split for r in results if r.split})
    abis = sorted({abi for r in results for abi in r.native_abis})
    libraries: dict[str, set[str]] = {}
    for result in results:
        for lib in result.native_libraries:
            libraries.setdefault(lib["abi"], set()).add(PurePosixPath(lib["path"]).name)
    abi_match = None
    if "x86" in libraries and "x86_64" in libraries:
        abi_match = libraries["x86"] == libraries["x86_64"]
    native_abi_sets_match = None
    if len(libraries) > 1:
        native_abi_sets_match = len({frozenset(names) for names in libraries.values()}) == 1
    all_native = [library for result in results for library in result.native_libraries]
    native_hardening = {
        "libraries_inspected": len(all_native),
        "gnu_relro_enabled": sum(bool(item["gnu_relro"]) for item in all_native),
        "non_executable_stack": sum(bool(item["non_executable_stack"]) for item in all_native),
        "bind_now_enabled": sum(bool(item["bind_now"]) for item in all_native),
        "writable_executable_segments": sum(bool(item["writable_executable_load_segment"]) for item in all_native),
        "text_relocations": sum(bool(item["text_relocations"]) for item in all_native),
        "soname_present": sum(bool(item["soname"]) for item in all_native),
        "libraries_with_rpath_or_runpath": sum(bool(item["rpath"] or item["runpath"]) for item in all_native),
    }

    group: list[Finding] = []
    if duplicate_input_names:
        group.append(Finding("ERROR", "duplicate_input_filename",
                             "The input batch contains duplicate APK basenames"))
    split_ids = [r.split for r in results if r.split]
    if len(split_ids) != len(set(split_ids)):
        group.append(Finding("ERROR", "duplicate_split_identity",
                             "Multiple APK files declare the same manifest split identity"))
    if any(r.package for r in results) and not any(r.split == "base" or r.filename == "base.apk" for r in results):
        group.append(Finding("ERROR", "base_apk_missing", "No base.apk was supplied; the split set is not independently installable"))
    if len(packages) > 1:
        group.append(Finding("ERROR", "mixed_packages", f"Multiple package IDs: {packages}"))
    if len(versions) > 1:
        group.append(Finding("ERROR", "mixed_versions", f"Multiple version codes: {versions}"))
    if len(stamps) > 1:
        group.append(Finding("ERROR", "mixed_certificate_stamps", "Certificate stamp hashes differ"))
    if native_abi_sets_match is False:
        group.append(Finding("WARN", "abi_library_sets_differ", "Native library filename sets differ across supplied ABIs"))
    if not group:
        group.append(Finding("INFO", "batch_consistent", "No cross-file identity mismatch detected"))

    all_pass = all(r.status == "PASS" for r in results)
    has_group_error = any(f.level == "ERROR" for f in group)
    return {
        "schema_version": 1,
        "summary": {
            "file_count": len(results),
            "files_pass": sum(r.status == "PASS" for r in results),
            "files_warn": sum(r.status == "WARN" for r in results),
            "files_error": sum(r.status == "ERROR" for r in results),
            "packages": packages, "version_codes": versions, "min_sdk_versions": sdks,
            "certificate_stamp_sha256": stamps, "split_names": splits, "native_abis": abis,
            "x86_x86_64_library_sets_match": abi_match,
            "native_abi_library_sets_match": native_abi_sets_match,
            "native_hardening": native_hardening,
            "batch_status": "INCOMPLETE" if has_group_error else ("PASS" if all_pass else "REVIEW"),
        },
        "group_findings": [asdict(f) for f in group],
        "files": [asdict(r) for r in results],
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# APK split batch audit", "",
        "Static integrity and metadata audit. Does not patch, re-sign, or cryptographically verify APK signatures.", "",
        "## Summary", "",
        f"- Files: **{s['file_count']}**",
        f"- Individual files: **{s['files_pass']} PASS / {s['files_warn']} WARN / {s['files_error']} ERROR**",
        f"- Package(s): {_safe_markdown(', '.join(s['packages']) or 'unknown')}",
        f"- Version code(s): {_safe_markdown(', '.join(s['version_codes']) or 'unknown')}",
        f"- minSdkVersion(s): {_safe_markdown(', '.join(s['min_sdk_versions']) or 'unknown')}",
        f"- Native ABI(s): {_safe_markdown(', '.join(s['native_abis']) or 'none')}",
        f"- x86/x86_64 library filename sets match: **{s['x86_x86_64_library_sets_match']}**",
        f"- Native library filename sets match across supplied ABIs: **{s['native_abi_library_sets_match']}**",
        f"- ELF hardening: **{s['native_hardening']['libraries_inspected']}** inspected; "
        f"RELRO {s['native_hardening']['gnu_relro_enabled']}, "
        f"NX stack {s['native_hardening']['non_executable_stack']}, "
        f"BIND_NOW {s['native_hardening']['bind_now_enabled']}, "
        f"W+X {s['native_hardening']['writable_executable_segments']}, "
        f"TEXTREL {s['native_hardening']['text_relocations']}",
        f"- Batch status: **{s['batch_status']}**", "", "## Cross-file findings", "",
    ]
    for finding in report["group_findings"]:
        lines.append(f"- **{finding['level']} {finding['code']}** - {_safe_markdown(finding['message'])}")
    lines += ["", "## Per-file results", "", "| File | Size | Status | Split | Libraries | SHA-256 |", "|---|---:|---|---|---:|---|"]
    for item in report["files"]:
        lines.append(f"| {_safe_markdown(item['filename'])} | {item['size_bytes']:,} B | {item['status']} | {_safe_markdown(item['split'] or 'unknown')} | {item['native_library_count']} | {item['sha256']} |")
    lines += ["", "## Native library inventory", "", "| ABI | ELF class | Count | Libraries |", "|---|---:|---:|---|"]
    inventory: dict[str, dict[str, Any]] = {}
    for item in report["files"]:
        for lib in item["native_libraries"]:
            entry = inventory.setdefault(lib["abi"], {"class": lib["elf_class"], "names": []})
            entry["names"].append(PurePosixPath(lib["path"]).name)
    for abi, entry in sorted(inventory.items()):
        names = ", ".join(sorted(set(entry["names"])))
        lines.append(f"| {abi} | {entry['class']}-bit | {len(set(entry['names']))} | {_safe_markdown(names)} |")
    lines += [
        "", "## ELF linker hardening", "",
        "| ELF library | ABI | Class | SONAME | Needed | GNU_RELRO | NX stack | BIND_NOW | W+X | TEXTREL |",
        "|---|---|---:|---|---|---|---|---|---|---|",
    ]
    for item in report["files"]:
        for lib in item["native_libraries"]:
            lines.append(
                f"| {_safe_markdown(lib['path'])} | {_safe_markdown(lib['abi'])} | "
                f"{lib['elf_class']} | {_safe_markdown(lib['soname'] or 'missing')} | "
                f"{_safe_markdown(', '.join(lib['needed']))} | "
                f"{lib['gnu_relro']} | {lib['non_executable_stack']} | {lib['bind_now']} | "
                f"{lib['writable_executable_load_segment']} | {lib['text_relocations']} |"
            )
    lines += ["", "## Integrity notes", ""]
    for item in report["files"]:
        for finding in item["findings"]:
            if finding["level"] != "INFO":
                lines.append(f"- {_safe_markdown(item['filename'])} - **{finding['level']} {finding['code']}**: {_safe_markdown(finding['message'])}")
    lines += [
        "", "## Handling decision", "",
        "Original APK bytes are retained unchanged. These are compiled delivery artifacts, not source projects. Binary changes require rebuilding and signing the complete compatible APK set with an authorized signing identity. The missing base APK prevents assembly and installation validation.", "",
        "Use Android SDK Build Tools: apksigner verify --verbose --print-certs path/to.apk for cryptographic signature verification.", "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apks", nargs="+", type=Path, help="APK files to audit")
    parser.add_argument("--json", dest="json_path", type=Path, help="Write machine-readable report")
    parser.add_argument("--markdown", dest="markdown_path", type=Path, help="Write Markdown report")
    args = parser.parse_args(argv)
    report = audit_batch(args.apks)
    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.json_path:
        write_report(args.json_path, report)
    if args.markdown_path:
        write_report_text(args.markdown_path, render_markdown(report))
    if not args.json_path and not args.markdown_path:
        print(payload, end="")
    summary = report["summary"]
    if summary["files_error"] > 0:
        return 2
    if summary["batch_status"] == "INCOMPLETE":
        return 3
    if summary["batch_status"] == "REVIEW" or summary["files_warn"] > 0:
        return 1
    if summary["batch_status"] == "PASS":
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
