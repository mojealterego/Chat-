import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from tools import provenance_registry as p

ROOT = Path(__file__).resolve().parents[1]


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / "sample.zip"
        with zipfile.ZipFile(self.archive, "w") as archive:
            archive.writestr("a.txt", b"alpha")
            archive.writestr("src/", b"")
            archive.writestr("../bad.txt", b"blocked")
        self.sha = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.entry = dict(batch="001", name="sample.zip", sha256=self.sha,
                          bytes=self.archive.stat().st_size, entries=3, files=2)
        self.write(p.MANIFEST, {"schema_version": 1, "archives": [self.entry], "duplicate_submissions": []})
        self.write(p.INTAKE, [])
        for path in ("docs/integrations/batch-002-archive-inventory.json",
                     "docs/integrations/external-archive-inventory.json"):
            self.write(path, {"archives": []})
        self.write(p.APK, {"release": {"version_code": 1}, "manifest_payload_files": [
            {"name": "base.apk", "sha256": None, "status": "MISSING"}],
            "meta_inf_files": []})

    def write(self, name, data):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(data))

    def manifest(self, *entries, duplicates=()):
        self.write(p.MANIFEST, {"schema_version": 1, "archives": list(entries),
                                "duplicate_submissions": list(duplicates)})

    def test_real_receipts(self):
        result = p.build(ROOT)
        self.assertGreaterEqual(result["summary"]["unique_archives"], 108)
        self.assertEqual(result["summary"]["missing_apk_files"], 1)
        self.assertEqual(result["summary"]["invalid_archive_receipts"], 1)
        self.assertGreater(result["summary"]["irrecoverable_sources"], 0)
        self.assertGreater(result["summary"]["unverified_sources"], 0)

    def test_completeness_is_separate_from_source_verification(self):
        args = ["--root", str(self.root)]
        self.assertEqual(p.main(args + ["build", "--require-complete"]), 0)
        self.assertEqual(p.main(args + ["build", "--require-verified"]), 2)

    def test_scan_and_build_roundtrip(self):
        self.assertEqual(p.main(["--root", str(self.root), "scan", self.sha, str(self.archive)]), 0)
        data = p.build(self.root)
        row = data["archives"][0]
        self.assertEqual(row["revision"]["value"], self.sha)
        self.assertIsNone(row["revision"]["upstream_commit"])
        self.assertEqual(row["members"]["hashed_files"], 1)
        self.assertEqual(row["members"]["rejected_entries"], 1)
        self.assertEqual(data["summary"]["missing_member_reports"], 0)
        receipt = json.loads(gzip.decompress((self.root / row["members"]["report"]).read_bytes()))
        self.assertEqual(receipt["entries"][0][4], hashlib.sha256(b"alpha").hexdigest())
        self.assertEqual(receipt["entries"][2][5], "QUARANTINED")
        self.assertEqual(p.main(["--root", str(self.root), "build"]), 0)
        self.assertEqual(p.main(["--root", str(self.root), "build", "--check"]), 0)
        self.assertEqual(p.main(["--root", str(self.root), "build", "--require-complete"]), 0)
        self.assertEqual(p.main(["--root", str(self.root), "build", "--require-verified"]), 2)
        (self.root / p.INDEX).write_text("{}")
        self.assertEqual(p.main(["--root", str(self.root), "build", "--check"]), 2)

    def test_strict_gate_accepts_complete_fixture_and_rejects_missing_report(self):
        with zipfile.ZipFile(self.archive, "w") as archive:
            archive.writestr("a.txt", b"alpha")
        sha = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.manifest(dict(self.entry, sha256=sha, bytes=self.archive.stat().st_size,
                           entries=1, files=1))
        self.write(p.APK, {"release": {"version_code": 1}, "manifest_payload_files": [],
                           "meta_inf_files": []})
        args = ["--root", str(self.root)]
        self.assertEqual(p.main(args + ["build", "--require-complete"]), 0)
        self.assertEqual(p.main(args + ["scan", sha, str(self.archive)]), 0)
        self.assertEqual(p.main(args + ["build", "--require-complete"]), 0)
        self.assertEqual(p.main(args + ["build", "--check", "--require-complete"]), 0)
        self.assertEqual(p.main(args + ["build", "--require-verified"]), 0)
        self.write(p.APK, {"release": {"version_code": 1}, "manifest_payload_files": [
            {"name": "base.apk", "sha256": None}], "meta_inf_files": []})
        self.assertEqual(p.main(args + ["build", "--require-complete"]), 0)
        self.assertEqual(p.main(args + ["build", "--require-verified"]), 2)

    def test_revision_hint_is_bound_to_zip_digest(self):
        row = p.archive_rows(self.root)[0][self.sha]
        self.assertIsNone(p.revision_hint(row, self.archive))
        with zipfile.ZipFile(self.archive, "a") as archive:
            archive.comment = b"1" * 40
        with self.assertRaisesRegex(ValueError, "size mismatch"):
            p.revision_hint(row, self.archive)
        row["bytes"] = self.archive.stat().st_size
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            p.revision_hint(row, self.archive)
        row["sha256"] = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.assertEqual(p.revision_hint(row, self.archive), "1" * 40)

    def test_invalid_revision_hint(self):
        self.write(p.HINTS, {self.sha: "main"})
        with self.assertRaisesRegex(ValueError, "Invalid revision hint"):
            p.build(self.root)

    def test_digest_and_size_mismatch(self):
        archive = self.root / "changed.zip"
        archive.write_bytes(b"x" * self.entry["bytes"])
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            p.scan(self.root, self.sha, archive)
        archive.write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "size mismatch"):
            p.scan(self.root, self.sha, archive)

    def test_quarantined_archive_cannot_promote_members(self):
        self.manifest(dict(self.entry, review="QUARANTINED"))
        report = p.scan(self.root, self.sha, self.archive)
        self.assertTrue(all(record[5] == "QUARANTINED" for record in report["entries"]))
        report["entries"][0][5] = "PENDING"
        with self.assertRaisesRegex(ValueError, "quarantine bypassed"):
            p.validate_members(p.archive_rows(self.root)[0][self.sha], report)

    def test_invalid_receipt_retained_without_claiming_hash(self):
        self.manifest(dict(self.entry, sha256="bad"))
        row = p.build(self.root)["archives"][0]
        self.assertIsNone(row["sha256"])
        self.assertEqual(row["reported_sha256"], "bad")
        self.assertEqual(row["revision"]["kind"], "UNRESOLVED")

    def test_duplicate_digest_and_reference(self):
        self.manifest(self.entry, self.entry)
        with self.assertRaisesRegex(ValueError, "Duplicate canonical"):
            p.archive_rows(self.root)
        self.manifest(self.entry, duplicates=[{"sha256": self.sha, "duplicate_of_batch": "001", "duplicate_of_name": "sample.zip"}])
        self.assertEqual(len(p.archive_rows(self.root)[1]), 1)
        self.manifest(self.entry, duplicates=[{"sha256": self.sha, "duplicate_of_batch": "002", "duplicate_of_name": "sample.zip"}])
        with self.assertRaisesRegex(ValueError, "Broken duplicate"):
            p.archive_rows(self.root)

    def test_invalid_member_records(self):
        row = p.archive_rows(self.root)[0][self.sha]
        for field, value in [(0, 9), (1, "../unsafe"), (2, "special"), (3, True),
                             (4, None), (5, "IMPROVED"), (6, ["forged"])]:
            with self.subTest(field=field):
                report = p.scan(self.root, self.sha, self.archive)
                report["entries"][0][field] = value
                with self.assertRaises(ValueError):
                    p.validate_members(row, report)
        report = p.scan(self.root, self.sha, self.archive)
        report["entries"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            p.validate_members(row, report)

    def test_missing_and_orphan_report(self):
        self.assertEqual(p.build(self.root)["summary"]["missing_member_reports"], 1)
        file = self.root / p.MEMBERS / ("0" * 64 + ".json.gz")
        file.parent.mkdir(parents=True)
        file.write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "Orphan"):
            p.build(self.root)

    def test_legacy_conflict_and_bad_json(self):
        path = "docs/integrations/batch-002-archive-inventory.json"
        self.write(path, {"archives": [dict(self.entry, files=99)]})
        with self.assertRaisesRegex(ValueError, "Conflicting archive"):
            p.archive_rows(self.root)
        (self.root / p.MANIFEST).write_text('{"schema_version":1,"schema_version":2}')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON"):
            p.archive_rows(self.root)

    def test_reject_unknown_archive(self):
        with self.assertRaisesRegex(ValueError, "Unknown archive"):
            p.scan(self.root, "0" * 64, self.archive)

    def test_reject_report_with_wrong_archive(self):
        report = p.scan(self.root, self.sha, self.archive)
        report["archive_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Wrong member"):
            p.validate_members(p.archive_rows(self.root)[0][self.sha], report)

    def test_quarantine_does_not_claim_verified_license(self):
        self.manifest(dict(self.entry, license="MIT", review="QUARANTINED"))
        row = p.archive_rows(self.root)[0][self.sha]
        self.assertEqual(row["license"]["claim"], "MIT")
        self.assertFalse(row["license"]["file_level_verified"])


if __name__ == "__main__":
    unittest.main()
