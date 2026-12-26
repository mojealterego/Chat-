import base64
import hashlib
import shutil
import tempfile
import unittest
from unittest.mock import patch
from subprocess import TimeoutExpired
from pathlib import Path

from tools.audit_apk_meta_inf import (
    MetaInfAuditError,
    _headers,
    _hash_payload,
    _openssl,
    _read_limited,
    _sections,
    _sha1_b64,
    _validate_entry_name,
    audit,
)


class MetaInfParserTests(unittest.TestCase):
    def test_sections_preserve_signed_crlf_framing(self):
        sections = _sections(
            b"Manifest-Version: 1.0\r\n\r\nName: base.apk\r\nSHA1-Digest: abc=\r\n\r\n"
        )
        self.assertEqual(len(sections), 2)
        self.assertEqual(sections[0], b"Manifest-Version: 1.0\r\n\r\n")
        self.assertEqual(_headers(sections[1])["Name"], "base.apk")

    def test_continuation_lines_are_unfolded(self):
        section = b"Name: a-very-long-\r\n name.apk\r\nSHA1-Digest: abc=\r\n\r\n"
        self.assertEqual(_headers(section)["Name"], "a-very-long-name.apk")


    def test_sections_reject_empty_ambiguous_sections(self):
        with self.assertRaises(MetaInfAuditError):
            _sections(b"Manifest-Version: 1.0\r\n\r\n\r\n\r\n")

    def test_sections_enforce_manifest_line_length(self):
        long_line = b"X-Long: " + (b"a" * 80) + b"\r\n\r\n"
        with self.assertRaises(MetaInfAuditError):
            _sections(long_line)

    def test_openssl_timeout_is_a_controlled_audit_error(self):
        with patch("tools.audit_apk_meta_inf.subprocess.run",
                   side_effect=TimeoutExpired(["openssl"], 1)):
            with self.assertRaisesRegex(MetaInfAuditError, "timeout"):
                _openssl("openssl", "version", timeout_seconds=1)


    def test_sha1_base64_uses_exact_bytes(self):
        self.assertEqual(_sha1_b64(b"abc"), "qZk+NkcGgWq6PiVxeFDCbJzQ2J0=")

    def test_lf_only_is_rejected(self):
        with self.assertRaises(MetaInfAuditError):
            _sections(b"Manifest-Version: 1.0\n\n")

    def test_duplicate_header_is_rejected(self):
        with self.assertRaises(MetaInfAuditError):
            _headers(b"Name: first.apk\r\nName: second.apk\r\n\r\n")

    def test_manifest_path_traversal_is_rejected(self):
        for name in ("../escape.apk", "/absolute.apk", "folder/../../escape.apk", "bad\\name.apk", "", ".", "folder//file.apk", "C:/escape.apk"):
            with self.subTest(name=name), self.assertRaises(MetaInfAuditError):
                _validate_entry_name(name)

    def test_payload_hashing_returns_sha1_and_sha256(self):
        data = b"chatplus-apkm-audit" * 10000
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "fixture.apk"
            path.write_bytes(data)
            sha1, sha256, size = _hash_payload(path)
        self.assertEqual(sha1, _sha1_b64(data))
        self.assertEqual(sha256, hashlib.sha256(data).hexdigest())
        self.assertEqual(size, len(data))


    def test_duplicate_header_is_rejected_case_insensitively(self):
        with self.assertRaises(MetaInfAuditError):
            _headers(b"Name: first.apk\r\nname: second.apk\r\n\r\n")

    def test_limited_metadata_reader_rejects_symlink_file_and_parent(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            real = root / "real"
            real.mkdir()
            target = real / "metadata.bin"
            target.write_bytes(b"safe")
            file_link = real / "linked.bin"
            file_link.symlink_to(target)
            with self.assertRaises(MetaInfAuditError):
                _read_limited(file_link, 1024)

            directory_link = root / "linked-dir"
            directory_link.symlink_to(real, target_is_directory=True)
            with self.assertRaises(MetaInfAuditError):
                _read_limited(directory_link / "metadata.bin", 1024)

    def test_payload_hashing_rejects_symlink_file_and_parent(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            real = root / "real"
            real.mkdir()
            target = real / "payload.bin"
            target.write_bytes(b"payload")
            file_link = real / "file-link.bin"
            file_link.symlink_to(target)
            with self.assertRaises(MetaInfAuditError):
                _hash_payload(file_link)

            parent_link = root / "parent-link"
            parent_link.symlink_to(real, target_is_directory=True)
            with self.assertRaises(MetaInfAuditError):
                _hash_payload(parent_link / "payload.bin")


    @unittest.skipUnless(shutil.which("openssl"), "OpenSSL is required for CMS verification")
    def test_uploaded_meta_inf_signature_and_section_digests(self):
        fixture = Path("apkm/meta-inf")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for name in ("MANIFEST.MF", "APKMIRRO.SF", "APKMIRRO.RSA"):
                encoded = (fixture / (name + ".base64")).read_text(encoding="ascii").strip()
                (root / name).write_bytes(base64.b64decode(encoded, validate=True))
            result = audit(root / "MANIFEST.MF", root / "APKMIRRO.SF", root / "APKMIRRO.RSA")
        self.assertEqual(result["status"], "METADATA_ONLY")
        self.assertEqual(result["manifest_entries"], 40)
        self.assertEqual(result["section_digests_pass"], 40)
        self.assertTrue(result["cms_signature_valid"])
        self.assertFalse(result["certificate_trust_validated"])
        self.assertEqual(len(result["payload_files_unchecked"]), 40)

    @unittest.skipUnless(shutil.which("openssl"), "OpenSSL is required for CMS verification")
    def test_uploaded_payload_directory_is_incomplete_when_files_are_missing(self):
        fixture = Path("apkm/meta-inf")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for name in ("MANIFEST.MF", "APKMIRRO.SF", "APKMIRRO.RSA"):
                encoded = (fixture / (name + ".base64")).read_text(encoding="ascii").strip()
                (root / name).write_bytes(base64.b64decode(encoded, validate=True))
            payload_dir = root / "payload"
            payload_dir.mkdir()
            result = audit(root / "MANIFEST.MF", root / "APKMIRRO.SF", root / "APKMIRRO.RSA", payload_dir)
            self.assertEqual(result["status"], "INCOMPLETE")
            self.assertEqual(result["payload_files_checked"], 0)
            self.assertEqual(result["payload_files_expected"], 40)
            with self.assertRaises(MetaInfAuditError):
                audit(root / "MANIFEST.MF", root / "APKMIRRO.SF", root / "APKMIRRO.RSA", payload_dir, True)



    @unittest.skipUnless(shutil.which("openssl"), "OpenSSL is required for CMS verification")
    def test_uploaded_payload_rejects_symlink_file(self):
        fixture = Path("apkm/meta-inf")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for name in ("MANIFEST.MF", "APKMIRRO.SF", "APKMIRRO.RSA"):
                encoded = (fixture / (name + ".base64")).read_text(encoding="ascii").strip()
                (root / name).write_bytes(base64.b64decode(encoded, validate=True))
            payload_dir = root / "payload"
            payload_dir.mkdir()
            target = payload_dir / "target.bin"
            target.write_bytes(b"untrusted")
            (payload_dir / "base.apk").symlink_to(target)
            with self.assertRaises(MetaInfAuditError):
                audit(root / "MANIFEST.MF", root / "APKMIRRO.SF",
                      root / "APKMIRRO.RSA", payload_dir)

    @unittest.skipUnless(shutil.which("openssl"), "OpenSSL is required for CMS verification")
    def test_uploaded_payload_rejects_symlink_root(self):
        fixture = Path("apkm/meta-inf")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for name in ("MANIFEST.MF", "APKMIRRO.SF", "APKMIRRO.RSA"):
                encoded = (fixture / (name + ".base64")).read_text(encoding="ascii").strip()
                (root / name).write_bytes(base64.b64decode(encoded, validate=True))
            payload_dir = root / "payload-real"
            payload_dir.mkdir()
            linked_dir = root / "payload-link"
            linked_dir.symlink_to(payload_dir, target_is_directory=True)
            with self.assertRaises(MetaInfAuditError):
                audit(root / "MANIFEST.MF", root / "APKMIRRO.SF",
                      root / "APKMIRRO.RSA", linked_dir)


if __name__ == "__main__":
    unittest.main()
