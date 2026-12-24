#!/usr/bin/env python3
"""Audit Android JAR-style META-INF manifest and detached PKCS#7 signature."""
from __future__ import annotations
import argparse, base64, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
from typing import Dict, List, Tuple

class MetaInfAuditError(RuntimeError):
    pass

def _sections(raw: bytes) -> List[bytes]:
    if b"\r\n" not in raw:
        raise MetaInfAuditError("Expected CRLF line endings in signed JAR metadata")
    return [part + b"\r\n\r\n" for part in raw.split(b"\r\n\r\n") if part]

def _headers(section: bytes) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for line in section.split(b"\r\n"):
        if line.startswith(b" ") and result:
            key = next(reversed(result))
            result[key] += line[1:].decode("utf-8")
        elif b": " in line:
            key, value = line.split(b": ", 1)
            result[key.decode("ascii")] = value.decode("utf-8")
    return result

def _sha1_b64(data: bytes) -> str:
    return base64.b64encode(hashlib.sha1(data).digest()).decode("ascii")

def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def audit(manifest_path: Path, sf_path: Path, rsa_path: Path,
          files_dir: Path | None = None, require_files: bool = False) -> dict:
    for path in (manifest_path, sf_path, rsa_path):
        if not path.is_file():
            raise MetaInfAuditError(f"Missing regular file: {path}")
    manifest_raw, sf_raw, rsa_raw = manifest_path.read_bytes(), sf_path.read_bytes(), rsa_path.read_bytes()
    manifest_sections, sf_sections = _sections(manifest_raw), _sections(sf_raw)
    if not manifest_sections or not sf_sections:
        raise MetaInfAuditError("Manifest or signature file is empty")
    manifest_main, sf_main = _headers(manifest_sections[0]), _headers(sf_sections[0])
    if manifest_main.get("Manifest-Version") != "1.0" or sf_main.get("Signature-Version") != "1.0":
        raise MetaInfAuditError("Unsupported or missing manifest/signature version")
    manifest_entries: Dict[str, Tuple[bytes, Dict[str, str]]] = {}
    sf_entries: Dict[str, Dict[str, str]] = {}
    for section in manifest_sections[1:]:
        attrs = _headers(section); name = attrs.get("Name")
        if not name or name in manifest_entries:
            raise MetaInfAuditError(f"Missing or duplicate manifest Name: {name!r}")
        manifest_entries[name] = (section, attrs)
    for section in sf_sections[1:]:
        attrs = _headers(section); name = attrs.get("Name")
        if not name or name in sf_entries:
            raise MetaInfAuditError(f"Missing or duplicate SF Name: {name!r}")
        sf_entries[name] = attrs
    if set(manifest_entries) != set(sf_entries):
        raise MetaInfAuditError("Manifest and SF entry names differ")
    whole_ok = _sha1_b64(manifest_raw) == sf_main.get("SHA1-Digest-Manifest")
    main_ok = _sha1_b64(manifest_sections[0]) == sf_main.get("SHA1-Digest-Manifest-Main-Attributes")
    if not whole_ok or not main_ok:
        raise MetaInfAuditError("Manifest digest recorded in .SF does not match")
    failures = [name for name, (raw, _) in manifest_entries.items()
                if _sha1_b64(raw) != sf_entries[name].get("SHA1-Digest")]
    if failures:
        raise MetaInfAuditError("Manifest section digest mismatch: " + ", ".join(failures))
    openssl = shutil.which("openssl")
    if not openssl:
        raise MetaInfAuditError("OpenSSL is required to verify PKCS#7 signature")
    with tempfile.TemporaryDirectory(prefix="chatplus-metainf-") as temp:
        verified = Path(temp) / "verified.sf"
        verify = subprocess.run([openssl,"cms","-verify","-inform","DER","-in",str(rsa_path),
            "-content",str(sf_path),"-noverify","-out",str(verified)],capture_output=True,text=True)
        if verify.returncode or not verified.is_file() or verified.read_bytes() != sf_raw:
            raise MetaInfAuditError("PKCS#7 signature verification failed: " + verify.stderr.strip())
        certs = subprocess.run([openssl,"pkcs7","-inform","DER","-in",str(rsa_path),"-print_certs"],capture_output=True)
        if certs.returncode:
            raise MetaInfAuditError("Unable to extract signer certificate")
        cert_pem = Path(temp) / "signer.pem"; cert_pem.write_bytes(certs.stdout)
        cert = subprocess.run([openssl,"x509","-in",str(cert_pem),"-noout","-subject","-issuer",
            "-serial","-dates","-fingerprint","-sha256"],capture_output=True,text=True)
        if cert.returncode:
            raise MetaInfAuditError("Unable to inspect signer certificate")
    payload, missing, unchecked, mismatches = [], [], [], []
    for name, (_, attrs) in sorted(manifest_entries.items()):
        item = {"name":name,"manifest_sha1":attrs.get("SHA1-Digest")}
        if files_dir is None:
            unchecked.append(name); item["file_status"]="NOT_CHECKED"
        else:
            candidate=(files_dir/name).resolve(); root=files_dir.resolve()
            if root not in candidate.parents or not candidate.is_file():
                missing.append(name); item["file_status"]="MISSING"
            else:
                digest=_sha1_b64(candidate.read_bytes()); item["actual_sha1"]=digest
                item["file_status"]="PASS" if digest==item["manifest_sha1"] else "MISMATCH"
                if digest!=item["manifest_sha1"]: mismatches.append(name)
        payload.append(item)
    if require_files and (missing or unchecked):
        raise MetaInfAuditError("Required payload files missing or unchecked")
    if mismatches:
        raise MetaInfAuditError("Payload SHA-1 mismatch: " + ", ".join(mismatches))
    return {
        "status":"PASS" if files_dir is not None and not missing else "PASS_METADATA_ONLY",
        "manifest_sha256":_sha256(manifest_raw),"sf_sha256":_sha256(sf_raw),"rsa_sha256":_sha256(rsa_raw),
        "manifest_entries":len(manifest_entries),"sf_entries":len(sf_entries),"entry_names_match":True,
        "manifest_digest_matches":whole_ok,"main_attributes_digest_matches":main_ok,
        "section_digests_pass":len(manifest_entries),"cms_signature_valid":True,
        "signer_certificate":cert.stdout.strip(),"payload_files_checked":len(payload)-len(missing)-len(unchecked),
        "payload_files_missing":missing,"payload_files_unchecked":unchecked,"payload":payload,
        "security_notes":[
            "CMS signature verified with embedded signer certificate; -noverify does not establish certificate trust.",
            "Embedded certificate identifies APKMirror.com, not OpenAI.",
            "Per-entry digests use SHA-1 and are not modern standalone integrity guarantees.",
            "Editing signed META-INF content or any covered payload invalidates the signature."
        ]
    }

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",type=Path,required=True); parser.add_argument("--sf",type=Path,required=True)
    parser.add_argument("--rsa",type=Path,required=True); parser.add_argument("--files-dir",type=Path)
    parser.add_argument("--require-files",action="store_true"); parser.add_argument("--json",type=Path)
    args=parser.parse_args()
    try: result=audit(args.manifest,args.sf,args.rsa,args.files_dir,args.require_files)
    except MetaInfAuditError as exc: parser.exit(2,f"META-INF AUDIT ERROR: {exc}\n")
    rendered=json.dumps(result,indent=2)
    if args.json: args.json.write_text(rendered+"\n",encoding="utf-8")
    print(rendered); return 0
if __name__=="__main__": raise SystemExit(main())
