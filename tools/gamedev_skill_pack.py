#!/usr/bin/env python3
"""Validate and install an untrusted GameDev Agent Skills ZIP as inert data."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import zipfile
from pathlib import PurePosixPath

MAX_FILES = 1000
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_MEMBER_BYTES = 20 * 1024 * 1024
MAX_SKILL_BYTES = 256 * 1024
EXPECTED_SKILLS = 83
CHUNK = 1024 * 1024


class SkillPackError(ValueError):
    pass


def validate_path(name: str) -> str:
    if not name or "\x00" in name or "\\" in name or name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        raise SkillPackError(f"Unsafe archive path: {name!r}")
    parts = (name[:-1] if name.endswith("/") else name).split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise SkillPackError(f"Unsafe archive path: {name!r}")
    return PurePosixPath(name).as_posix()


def read_member(archive: zipfile.ZipFile, info: zipfile.ZipInfo, limit: int) -> bytes:
    if info.file_size > limit:
        raise SkillPackError(f"Member exceeds size limit: {info.filename}")
    chunks = []
    size = 0
    with archive.open(info, "r") as source:
        while True:
            chunk = source.read(CHUNK)
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise SkillPackError(f"Member exceeded streamed size limit: {info.filename}")
            chunks.append(chunk)
    return b"".join(chunks)


def parse_skill_frontmatter(payload: bytes, path: str) -> tuple[str, str]:
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SkillPackError(f"Skill is not UTF-8: {path}") from exc
    if not text.startswith("---\n"):
        raise SkillPackError(f"Missing YAML frontmatter: {path}")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise SkillPackError(f"Unterminated YAML frontmatter: {path}")
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line or line[0].isspace() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key.strip() in values:
            raise SkillPackError(f"Duplicate frontmatter key {key.strip()}: {path}")
        values[key.strip()] = value.strip().strip("\"'")
    name = values.get("name", "")
    description = values.get("description", "")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", name):
        raise SkillPackError(f"Invalid skill name: {path}")
    if not description or len(description) > 1000:
        raise SkillPackError(f"Invalid skill description: {path}")
    return name, description


def inspect_skill_pack(path: str) -> dict:
    entries: list[dict] = []
    seen_paths: set[str] = set()
    seen_skills: set[str] = set()
    total = 0
    skill_count = 0
    license_found = False

    with zipfile.ZipFile(path, "r") as archive:
        infos = archive.infolist()
        if len(infos) > MAX_FILES:
            raise SkillPackError(f"Too many ZIP entries: {len(infos)}")
        for info in infos:
            raw_name = info.filename
            name = validate_path(raw_name)
            key = name.casefold()
            if key in seen_paths:
                raise SkillPackError(f"Duplicate/case-fold collision: {name}")
            seen_paths.add(key)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == stat.S_IFLNK or mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise SkillPackError(f"Symlink or special file is not allowed: {name}")
            if info.flag_bits & 0x1:
                raise SkillPackError(f"Encrypted member is not allowed: {name}")
            if info.is_dir():
                entries.append({"path": name, "kind": "directory", "status": "PASS"})
                continue

            total += info.file_size
            if total > MAX_TOTAL_BYTES:
                raise SkillPackError("Expanded pack exceeds total size limit")
            payload = read_member(archive, info, MAX_MEMBER_BYTES)
            digest = hashlib.sha256(payload).hexdigest()
            if name.rsplit("/", 1)[-1].upper() == "LICENSE" and b"Apache License" in payload[:4096]:
                license_found = True
            if name.endswith("/SKILL.md") or name == "SKILL.md":
                if len(payload) > MAX_SKILL_BYTES:
                    raise SkillPackError(f"Skill file exceeds size limit: {name}")
                skill_name, description = parse_skill_frontmatter(payload, name)
                if skill_name in seen_skills:
                    raise SkillPackError(f"Duplicate skill name: {skill_name}")
                seen_skills.add(skill_name)
                skill_count += 1
                entries.append({
                    "path": name, "kind": "skill", "name": skill_name,
                    "description": description, "size_bytes": len(payload),
                    "sha256": digest, "status": "PASS",
                })
            else:
                entries.append({
                    "path": name, "kind": "data", "size_bytes": len(payload),
                    "sha256": digest, "status": "PASS",
                })

    if not license_found:
        raise SkillPackError("Apache-2.0 LICENSE file was not found")
    if skill_count != EXPECTED_SKILLS:
        raise SkillPackError(f"Expected {EXPECTED_SKILLS} SKILL.md files, found {skill_count}")
    return {
        "schema_version": 1,
        "source_archive": os.path.basename(path),
        "license": "Apache-2.0",
        "skill_count": skill_count,
        "entry_count": len(entries),
        "expanded_bytes": total,
        "execution_performed": False,
        "entries": entries,
    }


def install_skill_pack(archive_path: str, destination: str) -> dict:
    report = inspect_skill_pack(archive_path)
    target = os.path.abspath(destination)
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    if os.path.lexists(target):
        raise SkillPackError("Destination already exists; refusing overwrite")
    staging = tempfile.mkdtemp(prefix=".chatplus-skills-", dir=parent)
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = validate_path(info.filename)
                destination_path = os.path.abspath(os.path.join(staging, *PurePosixPath(name).parts))
                if os.path.commonpath((staging, destination_path)) != staging:
                    raise SkillPackError(f"Destination escapes staging directory: {name}")
                os.makedirs(os.path.dirname(destination_path), exist_ok=True)
                payload = read_member(archive, info, MAX_MEMBER_BYTES)
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
                fd = os.open(destination_path, flags, 0o600)
                with os.fdopen(fd, "wb") as output:
                    output.write(payload)
        os.replace(staging, target)
        return report
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--report", help="Write JSON inspection report")
    parser.add_argument("--install-to", help="Install all pack files as inert data into a new directory")
    args = parser.parse_args()
    report = install_skill_pack(args.archive, args.install_to) if args.install_to else inspect_skill_pack(args.archive)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        with open(args.report, "x", encoding="utf-8") as output:
            output.write(rendered + "\n")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, SkillPackError) as error:
        raise SystemExit(f"Skill pack rejected: {error}")
