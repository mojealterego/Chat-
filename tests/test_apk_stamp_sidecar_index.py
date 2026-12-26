"""Security and regression tests for the production APK sidecar index validator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.apk_stamp_sidecars import (
    StampCertificateError,
    validate_indexed_sidecars,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRECTORY = ROOT / "apkm" / "stamp-sidecars"
SOURCE_INDEX = SOURCE_DIRECTORY / "index.json"
EXPECTED_COUNT = 36
EXPECTED_DIGEST_HEX = "3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d"
EXPECTED_PAYLOAD_SHA256 = "1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c"
EXPECTED_SIZE = 32


class SidecarIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source_index = json.loads(SOURCE_INDEX.read_text(encoding="utf-8"))
        if cls.source_index.get("sidecar_count") != EXPECTED_COUNT:
            raise RuntimeError("The committed sidecar index does not describe the expected 36-file inventory.")

    def make_inventory(self, root: Path) -> Path:
        root.mkdir(parents=True, exist_ok=True)
        for filename in self.source_index["files"]:
            source = SOURCE_DIRECTORY / filename
            (root / filename).write_bytes(source.read_bytes())
        (root / "index.json").write_text(
            json.dumps(self.source_index, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return root

    def read_index(self, directory: Path) -> dict:
        return json.loads((directory / "index.json").read_text(encoding="utf-8"))

    def write_index(self, directory: Path, index: dict) -> None:
        (directory / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def test_committed_inventory_passes_production_validator(self):
        result = validate_indexed_sidecars(SOURCE_DIRECTORY, expected_count=EXPECTED_COUNT)
        self.assertEqual(result["sidecar_count"], EXPECTED_COUNT)
        self.assertEqual(result["sidecar_size_bytes"], EXPECTED_SIZE)
        self.assertEqual(result["certificate_digest_hex"], EXPECTED_DIGEST_HEX)
        self.assertEqual(result["sidecar_payload_sha256"], EXPECTED_PAYLOAD_SHA256)
        self.assertEqual(result["distinct_payload_values"], 1)
        self.assertEqual(result["batch_count"], 4)
        self.assertEqual(result["split_dimension_counts"], {
            "language_splits": 25,
            "density_splits": 7,
            "abi_splits": 4,
        })
        self.assertTrue(result["validated"])

    def test_rejects_modified_binary_payload(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            filename = self.source_index["files"][0]
            (directory / filename).write_bytes(b"x" * EXPECTED_SIZE)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_extra_sidecar_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            (directory / "split_config.extra-stamp-cert-sha256").write_bytes(
                bytes.fromhex(EXPECTED_DIGEST_HEX)
            )
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_missing_indexed_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            (directory / self.source_index["files"][0]).unlink()
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_symlink_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            directory = self.make_inventory(root / "inventory")
            filename = self.source_index["files"][0]
            target = root / "payload.bin"
            target.write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            (directory / filename).unlink()
            (directory / filename).symlink_to(target)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_symlink_inventory_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            real_directory = self.make_inventory(root / "real")
            linked_directory = root / "linked"
            linked_directory.symlink_to(real_directory, target_is_directory=True)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(linked_directory)

    def test_rejects_symlink_in_parent_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            real_parent = root / "real-parent"
            directory = self.make_inventory(real_parent / "inventory")
            linked_parent = root / "linked-parent"
            linked_parent.symlink_to(real_parent, target_is_directory=True)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(linked_parent / "inventory")

    def test_rejects_case_insensitive_duplicate_names_in_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            index["files"][1] = index["files"][0].upper()
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_boolean_instead_of_integer_sidecar_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            index["sidecar_count"] = True
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_boolean_expected_count(self):
        with self.assertRaises(StampCertificateError):
            validate_indexed_sidecars(SOURCE_DIRECTORY, expected_count=True)

    def test_rejects_duplicate_json_object_keys(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            raw = (directory / "index.json").read_text(encoding="utf-8")
            raw = raw.replace(
                '"sidecar_count": 36,',
                '"sidecar_count": 36,\n  "sidecar_count": 36,',
                1,
            )
            (directory / "index.json").write_text(raw, encoding="utf-8")
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_nonstandard_json_numeric_constants(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            raw = (directory / "index.json").read_text(encoding="utf-8")
            raw = raw.replace('"sidecar_count": 36,', '"sidecar_count": NaN,', 1)
            (directory / "index.json").write_text(raw, encoding="utf-8")
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_overlapping_batch_partitions(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            duplicate = index["batches"][0]["files"][0]
            index["batches"][1]["files"].append(duplicate)
            index["batches"][1]["file_count"] += 1
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_overlapping_split_dimensions(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            index["density_splits"] = index["split_dimensions"]["density_splits"]
            index["split_dimensions"]["density_splits"].append(
                index["split_dimensions"]["language_splits"][0]
            )
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_signature_verification_claims(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            index["verification"]["apk_signature_verified"] = True
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)

    def test_rejects_unexpected_top_level_schema_keys(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = self.make_inventory(Path(temporary) / "inventory")
            index = self.read_index(directory)
            index["unreviewed"] = True
            self.write_index(directory, index)
            with self.assertRaises(StampCertificateError):
                validate_indexed_sidecars(directory)


if __name__ == "__main__":
    unittest.main()
