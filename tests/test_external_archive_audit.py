import stat, tempfile, unittest, zipfile
from pathlib import Path
from tools.external_archive_audit import ArchiveAuditError, audit_zip

class ExternalArchiveAuditTests(unittest.TestCase):
    def make_zip(self, entries, symlink=False):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "fixture.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in entries:
                archive.writestr(name, data)
            if symlink:
                info = zipfile.ZipInfo("link")
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, "target")
        return path

    def test_valid_archive_is_audited_without_extraction(self):
        result = audit_zip(self.make_zip([("project/README.md", b"safe"), ("project/src/main.kt", b"class Main")]))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["file_count"], 2)
        self.assertEqual(result["crc_check"], "PASS")
        self.assertFalse(result["extraction_performed"])
        self.assertFalse(result["execution_performed"])
        self.assertEqual(len(result["archive_sha256"]), 64)

    def test_path_traversal_is_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([("../escape.txt", b"bad")]))

    def test_absolute_path_is_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([("/etc/passwd", b"bad")]))

    def test_backslash_path_is_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([(r"..\\escape.txt", b"bad")]))

    def test_repeated_separator_is_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([("folder//file.txt", b"bad")]))

    def test_duplicate_casefolded_paths_are_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([("Readme.md", b"a"), ("README.MD", b"b")]))

    def test_symlink_entries_are_rejected(self):
        with self.assertRaises(ArchiveAuditError): audit_zip(self.make_zip([("safe.txt", b"ok")], symlink=True))

    def test_executable_payloads_are_flagged_not_executed(self):
        result = audit_zip(self.make_zip([("app.apk", b"not really an apk"), ("lib.so", b"binary")]))
        self.assertEqual(len(result["suspicious_binary_payloads"]), 2)
        self.assertFalse(result["execution_performed"])

    def test_corrupt_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "broken.zip"
            path.write_bytes(b"not a zip")
            with self.assertRaises(ArchiveAuditError): audit_zip(path)

    def test_suspicious_compression_ratio_is_rejected(self):
        with self.assertRaises(ArchiveAuditError):
            audit_zip(self.make_zip([("compressed.txt", b"A" * 200_000)]))

    def test_corrupt_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "broken.zip"
            path.write_bytes(b"not a zip")
            with self.assertRaises(ArchiveAuditError):
                audit_zip(path)

    def test_missing_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ArchiveAuditError): audit_zip(Path(temp) / "missing.zip")

if __name__ == "__main__":
    unittest.main()
