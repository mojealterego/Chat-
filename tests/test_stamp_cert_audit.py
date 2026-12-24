import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.stamp_cert_audit import StampAuditError, audit_directory, embedded_stamp, read_exact_stamp


STAMP = bytes.fromhex("3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d")


class StampCertAuditTests(unittest.TestCase):
    def make_pair(self, root: Path, name: str, detached: bytes = STAMP, embedded: bytes = STAMP):
        stamp_dir = root / "stamps"
        apk_dir = root / "apks"
        stamp_dir.mkdir(exist_ok=True)
        apk_dir.mkdir(exist_ok=True)
        (stamp_dir / f"split_config.{name}-stamp-cert-sha256").write_bytes(detached)
        with zipfile.ZipFile(apk_dir / f"split_config.{name}.apk", "w") as archive:
            archive.writestr("stamp-cert-sha256", embedded)
        return stamp_dir, apk_dir

    def test_detached_file_must_be_exactly_32_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad-stamp"
            path.write_bytes(b"x" * 31)
            with self.assertRaises(StampAuditError):
                read_exact_stamp(path)

    def test_embedded_entry_must_be_unique(self):
        with tempfile.TemporaryDirectory() as temp:
            apk = Path(temp) / "duplicate.apk"
            with zipfile.ZipFile(apk, "w") as archive:
                archive.writestr("stamp-cert-sha256", STAMP)
                archive.writestr("stamp-cert-sha256", STAMP)
            with self.assertRaises(StampAuditError):
                embedded_stamp(apk)

    def test_matching_detached_and_embedded_stamps_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            stamps, apks = self.make_pair(Path(temp), "zh")
            report = audit_directory(stamps, apks)
        self.assertEqual(report["files_found"], 1)
        self.assertEqual(report["files_passed"], 1)
        self.assertEqual(report["failures"], [])

    def test_one_byte_tamper_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            mutated = bytearray(STAMP)
            mutated[0] ^= 0x01
            stamps, apks = self.make_pair(Path(temp), "zh", bytes(mutated), STAMP)
            report = audit_directory(stamps, apks)
        self.assertEqual(report["files_passed"], 0)
        self.assertEqual(report["failures"], ["split_config.zh-stamp-cert-sha256"])

    def test_missing_corresponding_apk_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            stamps = Path(temp) / "stamps"
            apks = Path(temp) / "apks"
            stamps.mkdir()
            apks.mkdir()
            (stamps / "split_config.zh-stamp-cert-sha256").write_bytes(STAMP)
            report = audit_directory(stamps, apks)
        self.assertEqual(report["files_found"], 1)
        self.assertEqual(report["files_passed"], 0)
        self.assertEqual(len(report["failures"]), 1)


if __name__ == "__main__":
    unittest.main()
