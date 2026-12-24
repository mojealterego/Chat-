#!/usr/bin/env python3
"""Read-only, fail-closed audit of Android APKM JAR-style META-INF signatures."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from typing import Dict, List, Tuple

MAX_META_FILE_BYTES = 16 * 1024 * 1024
MAX_PAYLOAD_FILE_BYTES = 1024 * 1024 * 1024


class MetaInfAuditError(RuntimeError):
    """Invalid signed metadata, payload integrity failure or unavailable verifier."""


def _read_limited(path: Path, limit: int) -> bytes:
    if not path.is_file():
        raise MetaInfAuditError(f"Missing regular file: {path}")
    size = path.stat().st_size
    if size <= 0 or size > limit:
        raise MetaInfAuditError(f"File size outside allowed bounds ({size} bytes): {path.name}")
    return path.read_bytes()


def _sections(raw: bytes) -> List[bytes]:
    if not raw or b"\r\n" not in raw or not raw.endswith(b"\r\n\r\n"):
        raise MetaInfAuditError("Expected CRLF-framed JAR metadata ending with a blank line")
    if b"\n" in raw.replace(b"\r\n", b"") or b"\r" in raw.replace(b"\r\n", b""):
        raise MetaInfAuditError("Bare CR or LF found; signed metadata must retain CRLF bytes")
    return [part + b"\r\n\r\n" for part in raw[:-4].split(b"\r\n\r\n") if part]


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
        if key in result:
            raise MetaInfAuditError(f"Duplicate JAR manifest header: {key}")
        result[key] = value
        last_key = key
    return result


def _validate_entry_name(name: str) -> None:
    if not name or "\x00" in name or "\\" in name or ":" in name:
        raise MetaInfAuditError(f"Unsafe manifest entry name: {name!r}")
    path = PurePosixPath(name)
    raw_parts = name.split("/")
    if path.is_absolute() or any(part in ("", ".", "..") for part in raw_parts):
        raise MetaInfAuditError(f"Unsafe manifest entry path: {name!r}")

def _sha1_b64(data: bytes) -> str:
    return base64.b64encode(hashlib.sha1(data).digest()).decode("ascii")


def _hash_payload(path: Path) -> Tuple[str, str, int]:
    size = path.stat().st_size
    if size > MAX_PAYLOAD_FILE_BYTES:
        raise MetaInfAuditError(f"Payload exceeds size limit ({size} bytes): {path.name}")
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            sha1.update(chunk)
            sha256.update(chunk)
    return base64.b64encode(sha1.digest()).decode("ascii"), sha256.hexdigest(), size


def _openssl(openssl: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([openssl, *args], capture_output=True, text=True, check=False)


def audit(manifest_path: Path, sf_path: Path, rsa_path: Path,
          files_dir: Path | None = None, require_files: bool = False) -> dict:
    manifest_raw = _read_limited(manifest_path, MAX_META_FILE_BYTES)
    sf_raw = _read_limited(sf_path, MAX_META_FILE_BYTES)
    rsa_raw = _read_limited(rsa_path, MAX_META_FILE_BYTES)

    manifest_sections = _sections(manifest_raw)
    sf_sections = _sections(sf_raw)
    manifest_main = _headers(manifest_sections[0])
    sf_main = _headers(sf_sections[0])
    if manifest_main.get("Manifest-Version") != "1.0":
        raise MetaInfAuditError("Unsupported or missing Manifest-Version")
    if sf_main.get("Signature-Version") != "1.0":
        raise MetaInfAuditError("Unsupported or missing Signature-Version")

    manifest_entries: Dict[str, Tuple[bytes, Dict[str, str]]] = {}
    sf_entries: Dict[str, Dict[str, str]] = {}
    for section in manifest_sections[1:]:
        attrs = _headers(section)
        name = attrs.get("Name")
        _validate_entry_name(name or "")
        if name in manifest_entries:
            raise MetaInfAuditError(f"Duplicate manifest entry: {name}")
        if not attrs.get("SHA1-Digest"):
            raise MetaInfAuditError(f"Missing SHA1-Digest for manifest entry: {name}")
        manifest_entries[name] = (section, attrs)
    for section in sf_sections[1:]:
        attrs = _headers(section)
        name = attrs.get("Name")
        _validate_entry_name(name or "")
        if name in sf_entries:
            raise MetaInfAuditError(f"Duplicate .SF entry: {name}")
        if not attrs.get("SHA1-Digest"):
            raise MetaInfAuditError(f"Missing SHA1-Digest for .SF entry: {name}")
        sf_entries[name] = attrs

    if not manifest_entries:
        raise MetaInfAuditError("Manifest contains no payload entries")
    if set(manifest_entries) != set(sf_entries):
        raise MetaInfAuditError("Manifest and .SF entry names differ")

    manifest_digest = _sha1_b64(manifest_raw)
    main_attributes_digest = _sha1_b64(manifest_sections[0])
    whole_ok = manifest_digest == sf_main.get("SHA1-Digest-Manifest")
    main_ok = main_attributes_digest == sf_main.get("SHA1-Digest-Manifest-Main-Attributes")
    if not whole_ok or not main_ok:
        raise MetaInfAuditError("Manifest digest recorded in .SF does not match exact input bytes")

    section_failures = [
        name for name, (raw_section, _) in manifest_entries.items()
        if _sha1_b64(raw_section) != sf_entries[name].get("SHA1-Digest")
    ]
    if section_failures:
        raise MetaInfAuditError("Manifest section digest mismatch: " + ", ".join(section_failures))

    openssl = shutil.which("openssl")
    if not openssl:
        raise MetaInfAuditError("OpenSSL is required to verify the PKCS#7/CMS signature")
    with tempfile.TemporaryDirectory(prefix="chatplus-metainf-") as temp_dir:
        verified = Path(temp_dir) / "verified.sf"
        verify = _openssl(
            openssl, "cms", "-verify", "-inform", "DER", "-in", str(rsa_path),
            "-content", str(sf_path), "-noverify", "-out", str(verified)
        )
        if verify.returncode != 0 or not verified.is_file() or verified.read_bytes() != sf_raw:
            raise MetaInfAuditError("PKCS#7 signature verification failed: " + verify.stderr.strip())

        certs = subprocess.run(
            [openssl, "pkcs7", "-inform", "DER", "-in", str(rsa_path), "-print_certs"],
            capture_output=True, text=True, check=False
        )
        if certs.returncode != 0 or not certs.stdout.strip():
            raise MetaInfAuditError("Unable to extract signer certificate")
        cert_path = Path(temp_dir) / "signer.pem"
        cert_path.write_text(certs.stdout, encoding="utf-8")
        cert = _openssl(
            openssl, "x509", "-in", str(cert_path), "-noout", "-subject", "-issuer",
            "-serial", "-dates", "-fingerprint", "-sha256"
        )
        if cert.returncode != 0:
            raise MetaInfAuditError("Unable to inspect signer certificate")

    if files_dir is not None and not files_dir.is_dir():
        raise MetaInfAuditError(f"Payload directory is not a directory: {files_dir}")

    payload = []
    missing = []
    unchecked = []
    mismatches = []
    for name, (_, attrs) in sorted(manifest_entries.items()):
        item = {"name": name, "manifest_sha1": attrs["SHA1-Digest"]}
        if files_dir is None:
            unchecked.append(name)
            item["file_status"] = "NOT_CHECKED"
        else:
            candidate = (files_dir / PurePosixPath(name)).resolve()
            root = files_dir.resolve()
            if root not in candidate.parents or not candidate.is_file():
                missing.append(name)
                item["file_status"] = "MISSING"
            else:
                actual_sha1, actual_sha256, size = _hash_payload(candidate)
                item.update({"actual_sha1": actual_sha1, "sha256": actual_sha256, "size_bytes": size})
                item["file_status"] = "PASS" if actual_sha1 == item["manifest_sha1"] else "MISMATCH"
                if actual_sha1 != item["manifest_sha1"]:
                    mismatches.append(name)

        payload.append(item)

    if mismatches:
        raise MetaInfAuditError("Payload SHA-1 mismatch: " + ", ".join(mismatches))
    if require_files and (missing or unchecked):
        raise MetaInfAuditError(
            f"Required payload verification incomplete: {len(missing)} missing, {len(unchecked)} unchecked"
        )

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
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
