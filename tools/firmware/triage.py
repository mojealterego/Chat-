#!/usr/bin/env python3
"""Read-only firmware triage: hash input and inspect signatures without extraction."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CHUNK = 1024 * 1024
DEFAULT_MAX_BYTES = 512 * 1024 * 1024
DEFAULT_TIMEOUT = 60


class FirmwareTriageError(ValueError):
    pass


def sha256_file(path: Path, max_bytes: int) -> tuple[str, int]:
    if path.is_symlink() or not path.is_file():
        raise FirmwareTriageError("Firmware input must be a regular, non-symlink file")
    size = path.stat().st_size
    if size <= 0 or size > max_bytes:
        raise FirmwareTriageError(f"Firmware size outside allowed range: {size}")
    digest = hashlib.sha256()
    read = 0
    with path.open("rb") as source:
        while True:
            chunk = source.read(CHUNK)
            if not chunk:
                break
            read += len(chunk)
            if read > max_bytes:
                raise FirmwareTriageError("Firmware exceeded streamed size limit")
            digest.update(chunk)
    if read != size:
        raise FirmwareTriageError("Firmware changed while it was being hashed")
    return digest.hexdigest(), read


def inspect_firmware(path: str, *, max_bytes: int = DEFAULT_MAX_BYTES,
                     timeout: int = DEFAULT_TIMEOUT, binwalk: str = "binwalk") -> dict:
    firmware = Path(path)
    digest, size = sha256_file(firmware, max_bytes)
    executable = shutil.which(binwalk)
    if executable is None:
        raise FirmwareTriageError("binwalk is required for signature-only inspection")

    try:
        result = subprocess.run(
            [executable, "-B", "-q", "--", str(firmware)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
            check=False,
            shell=False,
            env={"PATH": os.path.dirname(executable), "LANG": "C", "LC_ALL": "C"},
        )
    except subprocess.TimeoutExpired as exc:
        raise FirmwareTriageError(f"binwalk timed out after {timeout} seconds") from exc
    except OSError as exc:
        raise FirmwareTriageError(f"Could not execute binwalk: {type(exc).__name__}") from exc

    output = (result.stdout or "") + "\n" + (result.stderr or "")
    if len(output) > 2 * 1024 * 1024:
        output = output[:2 * 1024 * 1024] + "\n[output truncated]"
    mips_hits = [
        line.strip()[:500] for line in output.splitlines()
        if re.search(r"\bMIPS\b", line, re.IGNORECASE)
    ]
    squashfs_hits = [
        line.strip()[:500] for line in output.splitlines()
        if re.search(r"\bSquashfs\b", line, re.IGNORECASE)
    ]
    return {
        "schema_version": 1,
        "input_name": firmware.name,
        "size_bytes": size,
        "sha256": digest,
        "binwalk_exit_code": result.returncode,
        "mips_signature_lines": mips_hits[:100],
        "squashfs_signature_lines": squashfs_hits[:100],
        "raw_output": output,
        "extraction_performed": False,
        "ghidra_executed": False,
        "exploit_executed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware")
    parser.add_argument("--output")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--binwalk", default="binwalk")
    args = parser.parse_args()
    if args.max_bytes <= 0 or args.timeout <= 0:
        parser.error("--max-bytes and --timeout must be positive")
    report = inspect_firmware(
        args.firmware, max_bytes=args.max_bytes, timeout=args.timeout, binwalk=args.binwalk
    )
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        destination = Path(args.output)
        if destination.exists() or destination.is_symlink():
            raise FirmwareTriageError("Refusing to overwrite an existing report")
        destination.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0 if report["binwalk_exit_code"] == 0 else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, FirmwareTriageError) as error:
        raise SystemExit(f"Firmware triage rejected: {error}")
