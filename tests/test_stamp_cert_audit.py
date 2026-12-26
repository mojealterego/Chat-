import json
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
            path = Path(temp) / "split_config.bad-stamp-cert-sha256"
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


    def test_detached_sidecar_rejects_symlink_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "payload.bin"
            target.write_bytes(STAMP)
            link = root / "split_config.zh-stamp-cert-sha256"
            link.symlink_to(target)
            with self.assertRaises(StampAuditError):
                read_exact_stamp(link)

    def test_detached_sidecar_rejects_symlink_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            actual = root / "actual"
            actual.mkdir()
            target = actual / "split_config.zh-stamp-cert-sha256"
            target.write_bytes(STAMP)
            link = root / "linked"
            link.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(StampAuditError):
                read_exact_stamp(link / target.name)

    def test_embedded_stamp_rejects_symlink_apk_and_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            actual = root / "actual"
            actual.mkdir()
            apk = actual / "split_config.zh.apk"
            with zipfile.ZipFile(apk, "w") as archive:
                archive.writestr("stamp-cert-sha256", STAMP)
            linked_file = root / "linked.apk"
            linked_file.symlink_to(apk)
            with self.assertRaises(StampAuditError):
                embedded_stamp(linked_file)
            linked_parent = root / "linked-parent"
            linked_parent.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(StampAuditError):
                embedded_stamp(linked_parent / apk.name)

    def test_embedded_stamp_rejects_symlink_zip_entry(self):
        import stat
        with tempfile.TemporaryDirectory() as temp:
            apk = Path(temp) / "split_config.zh.apk"
            with zipfile.ZipFile(apk, "w") as archive:
                link = zipfile.ZipInfo("stamp-cert-sha256")
                link.create_system = 3
                link.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(link, STAMP)
            with self.assertRaises(StampAuditError):
                embedded_stamp(apk)

    def test_audit_rejects_symlink_directory_and_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            stamps, apks = self.make_pair(root, "zh")
            linked_stamps = root / "linked-stamps"
            linked_stamps.symlink_to(stamps, target_is_directory=True)
            with self.assertRaises(StampAuditError):
                audit_directory(linked_stamps, apks)

            real_parent = root / "parent"
            real_parent.mkdir()
            nested = real_parent / "stamps"
            nested.mkdir()
            linked_parent = root / "linked-parent"
            linked_parent.symlink_to(real_parent, target_is_directory=True)
            with self.assertRaises(StampAuditError):
                audit_directory(linked_parent / "stamps", apks)

    def test_directory_casefold_duplicates_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            stamps, apks = self.make_pair(root, "zh")
            (stamps / "split_config.ZH-stamp-cert-sha256").write_bytes(STAMP)
            with self.assertRaises(StampAuditError):
                audit_directory(stamps, apks)

    def test_report_writer_replaces_symlink_without_modifying_target(self):
        from tools.apk_stamp_sidecars import write_report
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target.json"
            target.write_text("untouched", encoding="utf-8")
            output = root / "audit.json"
            output.symlink_to(target)
            write_report(output, {"status": "PASS"})
            self.assertFalse(output.is_symlink())
            self.assertEqual(target.read_text(encoding="utf-8"), "untouched")
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {"status": "PASS"})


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
