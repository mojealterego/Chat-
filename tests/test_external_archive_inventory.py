import json
import os
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.external_archive_inventory import build_report, inspect_archive, safe_member_name


class SafeMemberNameTests(unittest.TestCase):
    def test_rejects_traversal_and_platform_paths(self):
        for name in ("../escape", "/absolute", "C:/escape", "a/../b", "a//b", "a\\b", ""):
            with self.subTest(name=name):
                self.assertFalse(safe_member_name(name)[0])

    def test_accepts_nested_relative_path(self):
        self.assertEqual(safe_member_name("src/module/file.py"), (True, ""))


class ArchiveInventoryTests(unittest.TestCase):
    def make_zip(self, directory: str, entries: dict[str, bytes]) -> str:
        path = os.path.join(directory, "fixture.zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, payload in entries.items():
                archive.writestr(name, payload)
        return path

    def test_hashes_each_regular_file_without_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"src/a.py": b"alpha", "src/b.py": b"beta"})
            records = inspect_archive(path)
        files = [record for record in records if record.kind == "file"]
        self.assertEqual(len(files), 2)
        self.assertTrue(all(record.status == "PASS" and len(record.sha256) == 64 for record in files))

    def test_rejects_traversal_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"../escape.txt": b"blocked"})
            records = inspect_archive(path)
        self.assertEqual(records[0].status, "REJECTED")
        self.assertIn("path_traversal_or_empty_segment", records[0].reasons)

    def test_duplicate_names_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "duplicate.zip")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("same.txt", b"one")
                archive.writestr("same.txt", b"two")
            records = inspect_archive(path)
        self.assertTrue(any("duplicate_or_casefold_collision" in item.reasons for item in records))


    def test_casefold_collisions_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "casefold.zip")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Readme.txt", b"one")
                archive.writestr("README.TXT", b"two")
            records = inspect_archive(path)
        self.assertIn("duplicate_or_casefold_collision", records[1].reasons)

    def test_directory_paths_are_preserved_in_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "directory.zip")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("src/", b"")
            records = inspect_archive(path)
        self.assertEqual(records[0].path, "src/")
        self.assertEqual(records[0].status, "DIRECTORY")
    def test_member_size_limit_is_enforced(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"large.bin": b"x" * 2048})
            records = inspect_archive(path, max_member_bytes=100)
        self.assertEqual(records[0].status, "REJECTED")
        self.assertIn("member_size_limit_exceeded", records[0].reasons)

    def test_total_size_limit_is_enforced(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"a": b"x" * 80, "b": b"y" * 80})
            records = inspect_archive(path, max_total_bytes=100)
        self.assertEqual(sum(r.status == "REJECTED" for r in records), 2)
        self.assertTrue(all("archive_total_size_limit_exceeded" in r.reasons for r in records))


    def test_archive_source_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self.make_zip(directory, {"safe.txt": b"safe"})
            link = Path(directory) / "linked.zip"
            link.symlink_to(archive)
            with self.assertRaises(ValueError):
                inspect_archive(str(link))

    def test_archive_parent_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            actual = root / "actual"
            actual.mkdir()
            archive = self.make_zip(str(actual), {"safe.txt": b"safe"})
            linked = root / "linked"
            linked.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(ValueError):
                inspect_archive(str(linked / Path(archive).name))

    def test_zip_symlink_member_is_rejected_without_hashing_target(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "symlink.zip"
            with zipfile.ZipFile(path, "w") as archive:
                info = zipfile.ZipInfo("link")
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, "target.txt")
            records = inspect_archive(str(path))
        self.assertEqual(records[0].kind, "symlink")
        self.assertEqual(records[0].status, "REJECTED")
        self.assertIn("symlink_not_followed", records[0].reasons)

    def test_file_ancestor_conflict_rejects_both_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"node": b"file", "node/child.txt": b"child"})
            records = inspect_archive(path)
        self.assertTrue(all(record.status == "REJECTED" for record in records))
        self.assertTrue(any("regular_file_conflicts_with_child_path" in r.reasons for r in records))
        self.assertTrue(any("path_nested_under_regular_file" in r.reasons for r in records))

    def test_child_before_file_ancestor_is_also_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"node/child.txt": b"child", "node": b"file"})
            records = inspect_archive(path)
        self.assertTrue(all(record.status == "REJECTED" for record in records))

    def test_unicode_normalization_collision_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"caf\u00e9.txt": b"a", "cafe\u0301.txt": b"b"})
            records = inspect_archive(path)
        self.assertTrue(any("duplicate_or_casefold_collision" in r.reasons for r in records))

    def test_directory_entry_with_payload_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-dir.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("folder/", b"not-empty")
            records = inspect_archive(str(path))
        self.assertEqual(records[0].status, "REJECTED")
        self.assertIn("directory_entry_contains_payload", records[0].reasons)

    def test_resource_limits_reject_boolean_integer_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"ok.txt": b"ok"})
            with self.assertRaises(ValueError):
                inspect_archive(path, max_files=True)
            with self.assertRaises(ValueError):
                inspect_archive(path, max_total_bytes=True)


    def test_build_report_keeps_archive_level_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_zip(directory, {"readme.md": b"hello"})
            report = build_report([path])
        self.assertEqual(report["summary"]["archives"], 1)
        self.assertEqual(report["summary"]["passed_files"], 1)
        self.assertEqual(report["archives"][0]["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
