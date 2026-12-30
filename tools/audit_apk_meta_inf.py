#!/usr/bin/env python3
"""Read-only, fail-closed audit of Android APKM JAR-style META-INF signatures."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import stat
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from typing import Dict, List, Tuple

try:
    from .apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report
except ImportError:
    from apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report

MAX_META_FILE_BYTES = 16 * 1024 * 1024
MAX_PAYLOAD_FILE_BYTES = 1024 * 1024 * 1024


class MetaInfAuditError(RuntimeError):
    """Invalid signed metadata, payload integrity failure or unavailable verifier."""


class PayloadMissingError(MetaInfAuditError):
    """A signed payload path is absent from the supplied directory."""


def _read_limited(path: Path, limit: int) -> bytes:
    path = Path(path)
    if type(limit) is not int or limit < 1:
        raise MetaInfAuditError("Read limit must be a positive integer.")
    try:
        parent_fd = _open_directory_chain(path.parent)
    except (OSError, StampCertificateError) as exc:
        raise MetaInfAuditError(str(exc)) from exc
    try:
        try:
            payload = _read_regular_at(parent_fd, path.name, limit)
        except StampCertificateError as exc:
            raise MetaInfAuditError(str(exc)) from exc
    finally:
        os.close(parent_fd)
    if not payload:
        raise MetaInfAuditError(f"File is empty: {path.name}")
    return payload

def _sections(raw: bytes) -> List[bytes]:
    if not raw or b"\r\n" not in raw or not raw.endswith(b"\r\n\r\n"):
        raise MetaInfAuditError("Expected CRLF-framed JAR metadata ending with a blank line")
    if b"\n" in raw.replace(b"\r\n", b"") or b"\r" in raw.replace(b"\r\n", b""):
        raise MetaInfAuditError("Bare CR or LF found; signed metadata must retain CRLF bytes")
    parts = raw[:-4].split(b"\r\n\r\n")
    if not parts or any(not part for part in parts):
        raise MetaInfAuditError("JAR metadata contains an empty or ambiguous section.")
    if any(len(line) > 72 for part in parts for line in part.split(b"\r\n")):
        raise MetaInfAuditError("JAR metadata line exceeds the 72-byte specification limit.")
    return [part + b"\r\n\r\n" for part in parts]

def _headers(section: bytes) -> Dict[str, str]:
    result: Dict[str, str] = {}
    last_key: str | None = None
    for line in section.split(b"\r\n"):
        if not line:
            continue
        if line.startswith(b" "):
            if last_key is None:
                raise MetaInfAuditError("Header continuation has no preceding header")
            try:
                result[last_key] += line[1:].decode("utf-8", errors="strict")
            except UnicodeDecodeError as exc:
                raise MetaInfAuditError("Invalid UTF-8 header continuation") from exc
            continue
        if b": " not in line:
            raise MetaInfAuditError("Malformed JAR manifest header line")
        raw_key, raw_value = line.split(b": ", 1)
        try:
            key = raw_key.decode("ascii", errors="strict")
            value = raw_value.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise MetaInfAuditError("Invalid character encoding in JAR manifest header") from exc
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", key):
            raise MetaInfAuditError(f"Invalid JAR manifest header name: {key!r}")
        if any(existing.casefold() == key.casefold() for existing in result):
            raise MetaInfAuditError(f"Duplicate JAR manifest header (case-insensitive): {key}")
        result[key] = value
        last_key = key
    return result


def _get_header(headers: Dict[str, str], name: str) -> str | None:
    expected = name.casefold()
    return next((value for key, value in headers.items() if key.casefold() == expected), None)


def _validate_entry_name(name: str) -> None:
    if not name or "\x00" in name or "\\" in name or ":" in name:
        raise MetaInfAuditError(f"Unsafe manifest entry name: {name!r}")
    path = PurePosixPath(name)
    raw_parts = name.split("/")
    if path.is_absolute() or any(part in ("", ".", "..") for part in raw_parts):
        raise MetaInfAuditError(f"Unsafe manifest entry path: {name!r}")

def _sha1_b64(data: bytes) -> str:
    return base64.b64encode(hashlib.sha1(data).digest()).decode("ascii")


def _hash_payload_at(root_fd: int, name: str) -> Tuple[str, str, int]:
    _validate_entry_name(name)
    parts = name.split("/")
    directory_fd = os.dup(root_fd)
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    descriptor: int | None = None
    try:
        for component in parts[:-1]:
            try:
                child = os.open(component, directory_flags, dir_fd=directory_fd)
            except FileNotFoundError as exc:
                raise PayloadMissingError(f"Payload directory is missing: {component}") from exc
            if not stat.S_ISDIR(os.fstat(child).st_mode):
                os.close(child)
                raise MetaInfAuditError(f"Payload path component is not a directory: {component}")
            os.close(directory_fd)
            directory_fd = child

        filename = parts[-1]
        try:
            before = os.stat(filename, dir_fd=directory_fd, follow_symlinks=False)
        except FileNotFoundError as exc:
            raise PayloadMissingError(f"Payload is missing: {name}") from exc
        except OSError as exc:
            raise MetaInfAuditError(f"Cannot stat payload {name}: {exc}") from exc
        if not stat.S_ISREG(before.st_mode):
            raise MetaInfAuditError(f"Payload is not a regular non-symlink file: {name}")
        if before.st_size < 0 or before.st_size > MAX_PAYLOAD_FILE_BYTES:
            raise MetaInfAuditError(f"Payload exceeds size limit ({before.st_size} bytes): {name}")

        descriptor = os.open(
            filename, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            dir_fd=directory_fd,
        )
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
            raise MetaInfAuditError(f"Payload changed during secure open: {name}")
        sha1 = hashlib.sha1()
        sha256 = hashlib.sha256()
        size = 0
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_PAYLOAD_FILE_BYTES:
                raise MetaInfAuditError(f"Payload exceeds size limit while reading: {name}")
            sha1.update(chunk)
            sha256.update(chunk)
        after = os.fstat(descriptor)
        state_before = (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns)
        state_after = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        if state_before != state_after or size != opened.st_size:
            raise MetaInfAuditError(f"Payload changed while being hashed: {name}")
        return base64.b64encode(sha1.digest()).decode("ascii"), sha256.hexdigest(), size
    except OSError as exc:
        raise MetaInfAuditError(f"Cannot securely hash payload {name}: {exc}") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(directory_fd)


def _hash_payload(path: Path) -> Tuple[str, str, int]:
    path = Path(path)
    try:
        parent_fd = _open_directory_chain(path.parent)
    except (OSError, StampCertificateError) as exc:
        raise MetaInfAuditError(str(exc)) from exc
    try:
        return _hash_payload_at(parent_fd, path.name)
    finally:
        os.close(parent_fd)

def _openssl(openssl: str, *args: str, timeout_seconds: int = 30) -> subprocess.CompletedProcess:
    if type(timeout_seconds) is not int or timeout_seconds < 1 or timeout_seconds > 120:
        raise MetaInfAuditError("OpenSSL timeout must be between 1 and 120 seconds.")
    try:
        return subprocess.run(
            [openssl, *args],
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        raise MetaInfAuditError(f"OpenSSL command exceeded {timeout_seconds}-second timeout.") from exc
    except OSError as exc:
        raise MetaInfAuditError(f"Cannot execute OpenSSL: {exc}") from exc


def audit(manifest_path: Path, sf_path: Path, rsa_path: Path,
          files_dir: Path | None = None, require_files: bool = False) -> dict:
    manifest_raw = _read_limited(manifest_path, MAX_META_FILE_BYTES)
    sf_raw = _read_limited(sf_path, MAX_META_FILE_BYTES)
    rsa_raw = _read_limited(rsa_path, MAX_META_FILE_BYTES)

    manifest_sections = _sections(manifest_raw)
    sf_sections = _sections(sf_raw)
    manifest_main = _headers(manifest_sections[0])
    sf_main = _headers(sf_sections[0])
    if _get_header(manifest_main, "Manifest-Version") != "1.0":
        raise MetaInfAuditError("Unsupported or missing Manifest-Version")
    if _get_header(sf_main, "Signature-Version") != "1.0":
        raise MetaInfAuditError("Unsupported or missing Signature-Version")

    manifest_entries: Dict[str, Tuple[bytes, Dict[str, str]]] = {}
    sf_entries: Dict[str, Dict[str, str]] = {}
    for section in manifest_sections[1:]:
        attrs = _headers(section)
        name = _get_header(attrs, "Name")
        _validate_entry_name(name or "")
        if name in manifest_entries:
            raise MetaInfAuditError(f"Duplicate manifest entry: {name}")
        if not _get_header(attrs, "SHA1-Digest"):
            raise MetaInfAuditError(f"Missing SHA1-Digest for manifest entry: {name}")
        manifest_entries[name] = (section, attrs)
    for section in sf_sections[1:]:
        attrs = _headers(section)
        name = _get_header(attrs, "Name")
        _validate_entry_name(name or "")
        if name in sf_entries:
            raise MetaInfAuditError(f"Duplicate .SF entry: {name}")
        if not _get_header(attrs, "SHA1-Digest"):
            raise MetaInfAuditError(f"Missing SHA1-Digest for .SF entry: {name}")
        sf_entries[name] = attrs

    if not manifest_entries:
        raise MetaInfAuditError("Manifest contains no payload entries")
    if set(manifest_entries) != set(sf_entries):
        raise MetaInfAuditError("Manifest and .SF entry names differ")

    manifest_digest = _sha1_b64(manifest_raw)
    main_attributes_digest = _sha1_b64(manifest_sections[0])
    whole_ok = manifest_digest == _get_header(sf_main, "SHA1-Digest-Manifest")
    main_ok = main_attributes_digest == _get_header(sf_main, "SHA1-Digest-Manifest-Main-Attributes")
    if not whole_ok or not main_ok:
        raise MetaInfAuditError("Manifest digest recorded in .SF does not match exact input bytes")

    section_failures = [
        name for name, (raw_section, _) in manifest_entries.items()
        if _sha1_b64(raw_section) != _get_header(sf_entries[name], "SHA1-Digest")
    ]
    if section_failures:
        raise MetaInfAuditError("Manifest section digest mismatch: " + ", ".join(section_failures))

    openssl = shutil.which("openssl")
    if not openssl:
        raise MetaInfAuditError("OpenSSL is required to verify the PKCS#7/CMS signature")
    with tempfile.TemporaryDirectory(prefix="chatplus-metainf-") as temp_dir:
        snapshot_dir = Path(temp_dir)
        manifest_snapshot = snapshot_dir / "MANIFEST.MF"
        sf_snapshot = snapshot_dir / "APKMIRRO.SF"
        rsa_snapshot = snapshot_dir / "APKMIRRO.RSA"
        manifest_snapshot.write_bytes(manifest_raw)
        sf_snapshot.write_bytes(sf_raw)
        rsa_snapshot.write_bytes(rsa_raw)

        verified = snapshot_dir / "verified.sf"
        signer_path = snapshot_dir / "signer.pem"
        verify = _openssl(
            openssl, "cms", "-verify", "-inform", "DER", "-in", str(rsa_snapshot),
            "-content", str(sf_snapshot), "-noverify", "-signer", str(signer_path),
            "-out", str(verified)
        )
        if verify.returncode != 0 or not verified.is_file() or verified.read_bytes() != sf_raw:
            raise MetaInfAuditError("PKCS#7 signature verification failed: " + verify.stderr.strip())
        if not signer_path.is_file() or signer_path.stat().st_size <= 0:
            raise MetaInfAuditError("OpenSSL did not return the actual CMS signer certificate.")

        cert = _openssl(
            openssl, "x509", "-in", str(signer_path), "-noout", "-subject", "-issuer",
            "-serial", "-dates", "-fingerprint", "-sha256"
        )
        if cert.returncode != 0:
            raise MetaInfAuditError("Unable to inspect the CMS signer certificate.")

    payload_root_fd = None
    if files_dir is not None:
        try:
            payload_root_fd = _open_directory_chain(Path(files_dir))
        except (OSError, StampCertificateError) as exc:
            raise MetaInfAuditError(f"Payload root is not a safe regular directory: {files_dir}: {exc}") from exc

    payload = []
    missing = []
    unchecked = []
    mismatches = []
    try:
        for name, (_, attrs) in sorted(manifest_entries.items()):
            item = {"name": name, "manifest_sha1": _get_header(attrs, "SHA1-Digest")}
            if files_dir is None:
                unchecked.append(name)
                item["file_status"] = "NOT_CHECKED"
            else:
                try:
                    actual_sha1, actual_sha256, size = _hash_payload_at(payload_root_fd, name)
                except PayloadMissingError:
                    missing.append(name)
                    item["file_status"] = "MISSING"
                else:
                    item.update({
                        "actual_sha1": actual_sha1,
                        "sha256": actual_sha256,
                        "size_bytes": size,
                    })
                    item["file_status"] = (
                        "PASS" if actual_sha1 == item["manifest_sha1"] else "MISMATCH"
                    )
                    if actual_sha1 != item["manifest_sha1"]:
                        mismatches.append(name)
            payload.append(item)

        if mismatches:
            raise MetaInfAuditError("Payload SHA-1 mismatch: " + ", ".join(mismatches))
        if require_files and (missing or unchecked):
            raise MetaInfAuditError(
                f"Required payload verification incomplete: {len(missing)} missing, "
                f"{len(unchecked)} unchecked"
            )
    finally:
        if payload_root_fd is not None:
            os.close(payload_root_fd)
            payload_root_fd = None

    if files_dir is None:
        status = "METADATA_ONLY"
    elif missing:
        status = "INCOMPLETE"
    else:
        status = "PASS"

    checked_count = len(payload) - len(missing) - len(unchecked)
    return {
        "status": status,
        "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
        "sf_sha256": hashlib.sha256(sf_raw).hexdigest(),
        "rsa_sha256": hashlib.sha256(rsa_raw).hexdigest(),
        "manifest_entries": len(manifest_entries),
        "sf_entries": len(sf_entries),
        "entry_names_match": True,
        "manifest_digest_matches": whole_ok,
        "main_attributes_digest_matches": main_ok,
        "section_digests_pass": len(manifest_entries),
        "cms_signature_valid": True,
        "certificate_trust_validated": False,
        "signer_certificate": cert.stdout.strip(),
        "payload_files_expected": len(payload),
        "payload_files_checked": checked_count,
        "payload_files_missing": missing,
        "payload_files_unchecked": unchecked,
        "payload_digest_mismatches": mismatches,
        "payload": payload,
        "security_notes": [
            "CMS signature verified with the embedded signer certificate; -noverify does not establish certificate trust.",
            "Embedded certificate identifies APKMirror.com, not OpenAI.",
            "Per-entry SHA-1 digests are retained for compatibility with the original JAR-style manifest.",
            "SHA-256 hashes are also calculated for every available payload file.",
            "Editing signed META-INF content or any covered payload invalidates the existing signature."
        ]
    }


def audit_exit_code(result: dict) -> int:
    if not isinstance(result, dict):
        return 2
    status = result.get("status")
    if status == "PASS":
        return 0
    if status == "METADATA_ONLY":
        return 1
    if status == "INCOMPLETE":
        return 3
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--sf", type=Path, required=True)
    parser.add_argument("--rsa", type=Path, required=True)
    parser.add_argument("--files-dir", type=Path)
    parser.add_argument("--require-files", action="store_true")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.manifest, args.sf, args.rsa, args.files_dir, args.require_files)
    except MetaInfAuditError as exc:
        parser.exit(2, f"META-INF AUDIT ERROR: {exc}\n")
    rendered = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.json:
        try:
            write_report(args.json, result)
        except (OSError, StampCertificateError) as exc:
            parser.exit(2, f"META-INF REPORT ERROR: {exc}\n")
    print(rendered, end="")
    return audit_exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())
