import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tools.omega_repro_build import create_manifest, render, validate_manifest
from tools.omega_supply_chain import (
    ArtifactCoordinate,
    OmegaArtifactStore,
    OmegaResolver,
    SupplyChainError,
    sha256_bytes,
    sha512_bytes,
    verify_bytes,
    verify_lock,
)


class OmegaSupplyChainTests(unittest.TestCase):
    def test_coordinate_is_canonical_and_safe(self):
        coordinate = ArtifactCoordinate.parse("com.example:demo:1.2.3:sources@jar")
        self.assertEqual(coordinate.repository_path,
                         "com/example/demo/1.2.3/demo-1.2.3-sources.jar")
        self.assertEqual(str(coordinate), "com.example:demo:1.2.3:sources")

    def test_content_addressed_store_verifies_and_does_not_accept_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            data = b"omega-artifact"
            record = {"size": len(data), "sha256": sha256_bytes(data),
                      "sha512": sha512_bytes(data)}
            store = OmegaArtifactStore(Path(temp))
            path = store.put(data, record)
            self.assertTrue(store.has(record))
            path.write_bytes(b"tampered")
            self.assertFalse(store.has(record))

    def test_digest_mismatch_fails_closed(self):
        with self.assertRaisesRegex(SupplyChainError, "SHA-256"):
            verify_bytes(b"bad", {"size": 3, "sha256": "0" * 64})

    def test_resolver_never_downloads_unlocked_coordinate(self):
        resolver = OmegaResolver({"artifacts": []}, OmegaArtifactStore(Path(tempfile.mkdtemp())))
        with self.assertRaisesRegex(SupplyChainError, "nie jest przypięty"):
            resolver.resolve("com.example:unknown:1.0", offline=False)

    def test_lock_rejects_duplicate_and_accepts_explicit_unresolved(self):
        record = {"coordinate": "com.example:demo:1.0", "size": None,
                  "sha256": None, "verification_status": "UNRESOLVED",
                  "signature_status": "NOT_RUN"}
        result = verify_lock({"schema": 1, "artifacts": [record]})
        self.assertEqual(result["unresolved"], 1)
        with self.assertRaisesRegex(SupplyChainError, "duplikat"):
            verify_lock({"schema": 1, "artifacts": [record, record]})

    def test_reproducible_manifest_detects_input_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "supply-chain").mkdir()
            (root / "input.txt").write_text("one", encoding="utf-8")
            (root / "supply-chain/lock.json").write_text("{}\n", encoding="utf-8")
            manifest = create_manifest(root, ["input.txt"], "supply-chain/lock.json")
            self.assertEqual(validate_manifest(root, manifest)["status"], "PASS")
            (root / "input.txt").write_text("two", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "dryf wejścia"):
                validate_manifest(root, manifest)
            self.assertIn('"inputs"', render(manifest))


if __name__ == "__main__":
    unittest.main()
