"""Regression tests for the exact binary sidecar set shipped with Chat+."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import unittest
from pathlib import Path

EXPECTED_COUNT = 36
EXPECTED_DIGEST_HEX = "3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d"
EXPECTED_PAYLOAD_SHA256 = "1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c"
SIDECAR_NAME = re.compile(
    r"^split_config\.[a-z0-9][a-z0-9._-]*-stamp-cert-sha256$",
    re.IGNORECASE,
)
SIDECAR_SUFFIX = "-stamp-cert-sha256"
SIDECAR_BYTES = 32


class SidecarIndexError(ValueError):
    """Raised when the committed sidecar index and files are inconsistent."""


def _read_regular_file_no_follow(path: Path, limit: int) -> bytes:
    try:
        before = path.lstat()
    except OSError as error:
        raise SidecarIndexError(f"Cannot stat {path.name}: {error}") from error
    if not stat.S_ISREG(before.st_mode):
        raise SidecarIndexError(f"Not a regular non-symlink file: {path.name}")
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as source:
            after = os.fstat(source.fileno())
            if (
                not stat.S_ISREG(after.st_mode)
                or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)
            ):
                raise SidecarIndexError(f"File changed during verification: {path.name}")
            payload = source.read(limit + 1)
    except OSError as error:
        raise SidecarIndexError(f"Cannot read {path.name}: {error}") from error
    if len(payload) > limit:
        raise SidecarIndexError(f"File exceeds the permitted size: {path.name}")
    return payload


def _require_directory_no_follow(directory: Path) -> None:
    try:
        before = directory.lstat()
    except OSError as error:
        raise SidecarIndexError(f"Cannot stat sidecar directory: {error}") from error
    if not stat.S_ISDIR(before.st_mode):
        raise SidecarIndexError("Sidecar inventory path must be a regular non-symlink directory.")

    flags = os.O_RDONLY
    if hasattr(os, "O_DIRECTORY"):
        flags |= os.O_DIRECTORY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        descriptor = os.open(directory, flags)
        try:
            after = os.fstat(descriptor)
            if (
                not stat.S_ISDIR(after.st_mode)
                or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)
            ):
                raise SidecarIndexError("Sidecar directory changed during validation.")
        finally:
            os.close(descriptor)
    except OSError as error:
        raise SidecarIndexError(f"Cannot open sidecar directory safely: {error}") from error


def validate_sidecar_index(directory: Path, expected_count: int = EXPECTED_COUNT) -> dict:
    if type(expected_count) is not int or expected_count < 1:
        raise SidecarIndexError("Expected sidecar count must be a positive integer.")
    _require_directory_no_follow(directory)
    index_path = directory / "index.json"
    try:
        index_bytes = _read_regular_file_no_follow(index_path, 256 * 1024)
        index = json.loads(index_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise SidecarIndexError("Sidecar index is not valid UTF-8 JSON.") from error

    if not isinstance(index, dict) or type(index.get("schema_version")) is not int or index["schema_version"] != 1:
        raise SidecarIndexError("Unsupported sidecar index schema.")
    if type(index.get("sidecar_count")) is not int or index["sidecar_count"] != expected_count:
        raise SidecarIndexError(f"Expected an index of exactly {expected_count} sidecars.")
    if type(index.get("sidecar_size_bytes")) is not int or index["sidecar_size_bytes"] != SIDECAR_BYTES:
        raise SidecarIndexError("Index sidecar byte length does not match the binary contract.")
    indexed_digest = index.get("certificate_digest_hex")
    indexed_payload_sha = index.get("sidecar_payload_sha256")
    if not isinstance(indexed_digest, str) or indexed_digest.casefold() != EXPECTED_DIGEST_HEX:
        raise SidecarIndexError("Index certificate digest differs from the audited source files.")
    if not isinstance(indexed_payload_sha, str) or indexed_payload_sha.casefold() != EXPECTED_PAYLOAD_SHA256:
        raise SidecarIndexError("Index payload SHA-256 differs from the audited source files.")
    if index.get("all_sidecar_payloads_byte_identical") is not True:
        raise SidecarIndexError("Index does not assert identical split payloads.")
    if type(index.get("distinct_payload_values")) is not int or index["distinct_payload_values"] != 1:
        raise SidecarIndexError("Index must record exactly one distinct payload value.")

    indexed_files = index.get("files")
    if not isinstance(indexed_files, list) or len(indexed_files) != expected_count:
        raise SidecarIndexError("Index file list has an invalid shape or count.")
    if any(not isinstance(name, str) or not SIDECAR_NAME.fullmatch(name) for name in indexed_files):
        raise SidecarIndexError("Index contains a non-canonical sidecar filename.")
    if len({name.casefold() for name in indexed_files}) != expected_count:
        raise SidecarIndexError("Index contains duplicate sidecar names.")

    try:
        actual_files = sorted(
            (
                item.name
                for item in directory.iterdir()
                if item.name.casefold().endswith(SIDECAR_SUFFIX)
            ),
            key=str.casefold,
        )
    except OSError as error:
        raise SidecarIndexError(f"Cannot enumerate sidecar directory: {error}") from error
    if actual_files != sorted(indexed_files, key=str.casefold):
        raise SidecarIndexError("Directory contents do not match the indexed sidecar set.")

    for filename in indexed_files:
        payload = _read_regular_file_no_follow(directory / filename, SIDECAR_BYTES)
        if len(payload) != SIDECAR_BYTES:
            raise SidecarIndexError(f"{filename} must contain exactly {SIDECAR_BYTES} bytes.")
        if payload.hex() != EXPECTED_DIGEST_HEX:
            raise SidecarIndexError(f"{filename} embeds a different certificate digest.")
        if hashlib.sha256(payload).hexdigest() != EXPECTED_PAYLOAD_SHA256:
            raise SidecarIndexError(f"{filename} payload SHA-256 does not match the audit.")

    return {
        "sidecar_count": len(indexed_files),
        "sidecar_size_bytes": SIDECAR_BYTES,
        "certificate_digest_hex": EXPECTED_DIGEST_HEX,
        "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
        "distinct_payload_values": 1,
        "validated": True,
    }


class SidecarIndexTests(unittest.TestCase):
    def test_committed_sidecar_index_matches_all_binary_files(self):
        repository_root = Path(__file__).resolve().parents[1]
        result = validate_sidecar_index(repository_root / "apkm" / "stamp-sidecars")
        self.assertEqual(result["sidecar_count"], EXPECTED_COUNT)
        self.assertEqual(result["sidecar_size_bytes"], SIDECAR_BYTES)
        self.assertTrue(result["validated"])

    def test_rejects_modified_binary_payload(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            payload = bytes.fromhex(EXPECTED_DIGEST_HEX)
            filename = "split_config.test-stamp-cert-sha256"
            (directory / filename).write_bytes(payload)
            (directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 1,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [filename],
                }),
                encoding="utf-8",
            )
            (directory / filename).write_bytes(b"x" * SIDECAR_BYTES)
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=1)

    def test_rejects_extra_sidecar_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            filename = "split_config.test-stamp-cert-sha256"
            (directory / filename).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            (directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 1,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [filename],
                }),
                encoding="utf-8",
            )
            (directory / "split_config.extra-stamp-cert-sha256").write_bytes(
                bytes.fromhex(EXPECTED_DIGEST_HEX)
            )
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=1)

    def test_rejects_symlink_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            filename = "split_config.test-stamp-cert-sha256"
            target = directory / "target.bin"
            target.write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            link = directory / filename
            link.symlink_to(target)
            (directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 1,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [filename],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=1)


    def test_rejects_missing_indexed_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            filename = "split_config.test-stamp-cert-sha256"
            (directory / filename).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            (directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 1,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [filename],
                }),
                encoding="utf-8",
            )
            (directory / filename).unlink()
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=1)

    def test_rejects_symlink_sidecar_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            real_directory = root / "real-sidecars"
            real_directory.mkdir()
            filename = "split_config.test-stamp-cert-sha256"
            (real_directory / filename).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            (real_directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 1,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [filename],
                }),
                encoding="utf-8",
            )
            linked_directory = root / "linked-sidecars"
            linked_directory.symlink_to(real_directory, target_is_directory=True)
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(linked_directory, expected_count=1)

    def test_rejects_duplicate_case_insensitive_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            first = "split_config.test-stamp-cert-sha256"
            second = "split_config.TEST-stamp-cert-sha256"
            (directory / first).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            (directory / "index.json").write_text(
                json.dumps({
                    "schema_version": 1,
                    "sidecar_count": 2,
                    "sidecar_size_bytes": SIDECAR_BYTES,
                    "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                    "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                    "all_sidecar_payloads_byte_identical": True,
                    "distinct_payload_values": 1,
                    "files": [first, second],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=2)

    def test_rejects_boolean_instead_of_integer_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            filename = "split_config.test-stamp-cert-sha256"
            (directory / filename).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            index = {
                "schema_version": 1,
                "sidecar_count": True,
                "sidecar_size_bytes": SIDECAR_BYTES,
                "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                "all_sidecar_payloads_byte_identical": True,
                "distinct_payload_values": 1,
                "files": [filename],
            }
            (directory / "index.json").write_text(json.dumps(index), encoding="utf-8")
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=1)

    def test_rejects_boolean_expected_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            filename = "split_config.test-stamp-cert-sha256"
            (directory / filename).write_bytes(bytes.fromhex(EXPECTED_DIGEST_HEX))
            index = {
                "schema_version": 1,
                "sidecar_count": 1,
                "sidecar_size_bytes": SIDECAR_BYTES,
                "certificate_digest_hex": EXPECTED_DIGEST_HEX,
                "sidecar_payload_sha256": EXPECTED_PAYLOAD_SHA256,
                "all_sidecar_payloads_byte_identical": True,
                "distinct_payload_values": 1,
                "files": [filename],
            }
            (directory / "index.json").write_text(json.dumps(index), encoding="utf-8")
            with self.assertRaises(SidecarIndexError):
                validate_sidecar_index(directory, expected_count=True)




    def test_committed_index_passes_hardened_production_validator(self):
        from tools.apk_stamp_sidecars import validate_indexed_sidecars

        repository_root = Path(__file__).resolve().parents[1]
        result = validate_indexed_sidecars(
            repository_root / "apkm" / "stamp-sidecars",
            expected_count=EXPECTED_COUNT,
        )
        self.assertEqual(result["sidecar_count"], EXPECTED_COUNT)
        self.assertEqual(result["sidecar_size_bytes"], SIDECAR_BYTES)
        self.assertEqual(result["certificate_digest_hex"], EXPECTED_DIGEST_HEX)
        self.assertEqual(result["sidecar_payload_sha256"], EXPECTED_PAYLOAD_SHA256)
        self.assertEqual(result["split_dimension_counts"], {
            "language_splits": 25,
            "density_splits": 7,
            "abi_splits": 4,
        })
        self.assertTrue(result["validated"])

if __name__ == "__main__":
    unittest.main()
