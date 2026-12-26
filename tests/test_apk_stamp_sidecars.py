import json
import tempfile
import unittest
from pathlib import Path

from tools.apk_stamp_sidecars import (
    StampCertificateError,
    inspect_sidecar,
    validate_sidecars,
    write_report,
)

DIGEST = bytes.fromhex("3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d")


class ApkStampSidecarTests(unittest.TestCase):
    def make_files(self, root, names, payload=DIGEST):
        paths = []
        for name in names:
            path = Path(root) / name
            path.write_bytes(payload)
            paths.append(path)
        return paths

    def test_validates_identical_split_certificate_digests(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, [
                "split_config.zh-stamp-cert-sha256",
                "split_config.x86-stamp-cert-sha256",
                "split_config.xxhdpi-stamp-cert-sha256",
            ])
            report = validate_sidecars(paths, DIGEST.hex(), expected_count=3)
        self.assertEqual(report["split_count"], 3)
        self.assertEqual(report["expected_split_count"], 3)
        self.assertTrue(report["split_count_matches_expected"])
        self.assertEqual(report["certificate_digest_hex"], DIGEST.hex())
        self.assertTrue(report["all_split_digests_identical"])
        self.assertFalse(report["apk_signature_verified"])
        self.assertFalse(report["sidecars_modified"])

    def test_rejects_wrong_length(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_files(root, ["split_config.zh-stamp-cert-sha256"], b"short")[0]
            with self.assertRaises(StampCertificateError):
                inspect_sidecar(path)

    def test_rejects_wrong_filename(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_files(root, ["stamp.bin"])[0]
            with self.assertRaises(StampCertificateError):
                inspect_sidecar(path)

    def test_rejects_noncanonical_split_filename(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_files(root, ["other.zh-stamp-cert-sha256"])[0]
            with self.assertRaises(StampCertificateError):
                inspect_sidecar(path)

    def test_rejects_cross_split_mismatch(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, [
                "split_config.a-stamp-cert-sha256",
                "split_config.b-stamp-cert-sha256",
            ])
            paths[1].write_bytes(b"x" * 32)
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths)

    def test_rejects_expected_digest_mismatch_and_malformed_value(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, ["split_config.zh-stamp-cert-sha256"])
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths, "0" * 64)
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths, "not-a-digest")

    def test_rejects_unexpected_file_count(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, ["split_config.zh-stamp-cert-sha256"])
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths, expected_count=2)
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths, expected_count=0)

    def test_rejects_case_insensitive_duplicate_names(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, [
                "split_config.xxhdpi-stamp-cert-sha256",
                "split_config.XXHDPI-stamp-cert-sha256",
            ])
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths)

    def test_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "target"
            target.write_bytes(DIGEST)
            link = Path(root) / "split_config.zh-stamp-cert-sha256"
            link.symlink_to(target)
            with self.assertRaises(StampCertificateError):
                inspect_sidecar(link)

    def test_report_is_written_as_valid_json(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, ["split_config.zh-stamp-cert-sha256"])
            report = validate_sidecars(paths)
            output = Path(root) / "report.json"
            write_report(output, report)
            parsed = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(parsed["certificate_digest_hex"], DIGEST.hex())



    def test_rejects_boolean_expected_count(self):
        with tempfile.TemporaryDirectory() as root:
            paths = self.make_files(root, ["split_config.zh-stamp-cert-sha256"])
            with self.assertRaises(StampCertificateError):
                validate_sidecars(paths, expected_count=True)

    def test_rejects_single_path_argument(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_files(root, ["split_config.zh-stamp-cert-sha256"])[0]
            with self.assertRaises(StampCertificateError):
                validate_sidecars(path)

    def test_rejects_symlink_parent_component(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root) / "actual"
            actual.mkdir()
            path = self.make_files(actual, ["split_config.zh-stamp-cert-sha256"])[0]
            linked = Path(root) / "linked"
            linked.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(StampCertificateError):
                inspect_sidecar(linked / path.name)

    def test_report_is_private_and_atomically_replaces_symlink(self):
        import stat
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "target.json"
            target.write_text("untouched", encoding="utf-8")
            output = Path(root) / "report.json"
            output.symlink_to(target)
            write_report(output, {"safe": True})
            self.assertFalse(output.is_symlink())
            self.assertEqual(target.read_text(encoding="utf-8"), "untouched")
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {"safe": True})
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)

    def test_report_rejects_symlink_parent_directory(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root) / "actual"
            actual.mkdir()
            linked = Path(root) / "linked"
            linked.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(StampCertificateError):
                write_report(linked / "report.json", {"safe": True})

if __name__ == "__main__":
    unittest.main()
