import hashlib
import tempfile
import time
import unittest
from pathlib import Path

from chatcore.model_download import (
    GGUF_MAGIC, DownloadMetadata, HttpResponse, ModelTransferError, QuotaStore,
    ResumableDownloader, import_saf_file, validate_gguf_header, validate_metadata,
)


class ModelDownloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.payload = GGUF_MAGIC + (3).to_bytes(4, "little") + b"metadata" * 10
        self.digest = hashlib.sha256(self.payload).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def test_etag_range_resume_and_if_range(self):
        store = QuotaStore(self.root / "models", 1024 * 1024)
        partial = store.root / "repo" / "model.gguf.part"
        partial.parent.mkdir(parents=True)
        partial.write_bytes(self.payload[:8])
        calls = []
        def opener(_url, headers):
            calls.append(dict(headers))
            return HttpResponse(206, {"ETag": '"v1"', "Content-Range": f"bytes 8-{len(self.payload)-1}/{len(self.payload)}"}, self.payload[8:])
        result = ResumableDownloader(store, opener).download("https://hf.invalid/model", "repo/model.gguf", len(self.payload), self.digest, '"v1"')
        self.assertEqual(result.read_bytes(), self.payload)
        self.assertEqual(calls[0]["Range"], "bytes=8-")
        self.assertEqual(calls[0]["If-Range"], '"v1"')
        self.assertFalse(partial.exists())

    def test_server_ignoring_range_restarts_safely(self):
        store = QuotaStore(self.root / "models", 1024 * 1024)
        (store.root / "model.gguf.part").write_bytes(b"wrong-prefix")
        result = ResumableDownloader(store, lambda _u, _h: HttpResponse(200, {}, self.payload)).download("u", "model.gguf", len(self.payload), self.digest)
        self.assertEqual(result.read_bytes(), self.payload)

    def test_changed_etag_discards_partial_before_restart(self):
        store = QuotaStore(self.root / "models", 1024 * 1024)
        partial = store.root / "model.gguf.part"
        partial.write_bytes(self.payload[:8])
        calls = []
        def opener(_url, headers):
            calls.append(dict(headers))
            if len(calls) == 1:
                return HttpResponse(206, {"ETag": '"v2"'}, self.payload[8:])
            return HttpResponse(200, {"ETag": '"v2"'}, self.payload)
        result = ResumableDownloader(store, opener).download("u", "model.gguf", len(self.payload), self.digest, '"v1"')
        self.assertEqual(result.read_bytes(), self.payload)
        self.assertIn("Range", calls[0])
        self.assertNotIn("Range", calls[1])

    def test_corrupt_hash_is_not_promoted(self):
        store = QuotaStore(self.root / "models", 1024 * 1024)
        with self.assertRaises(ModelTransferError):
            ResumableDownloader(store, lambda _u, _h: HttpResponse(200, {}, self.payload), retries=0).download("u", "model.gguf", len(self.payload), "0" * 64)
        self.assertFalse((store.root / "model.gguf").exists())

    def test_quota_orphan_cleanup_and_delete(self):
        store = QuotaStore(self.root / "models", 10)
        orphan = store.root / "old.gguf.part"
        orphan.write_bytes(b"123")
        old = time.time() - 100
        import os
        os.utime(orphan, (old, old))
        self.assertEqual(store.remove_orphans(10, now=time.time()), ["old.gguf.part"])
        (store.root / "model.gguf").write_bytes(b"x")
        store.delete_model("model.gguf")
        with self.assertRaises(ModelTransferError):
            store.delete_model("../escape.gguf")

    def test_metadata_requires_license_acceptance_for_gated_model(self):
        base = {"repository": "a/b", "revision": "a" * 40, "path": "m.gguf", "size_bytes": 1, "sha256": "a" * 64, "license": {"id": "llama", "gated": True}}
        with self.assertRaises(ModelTransferError):
            validate_metadata(base)
        base["license"]["accepted"] = True
        validate_metadata(base)
        DownloadMetadata("a/b", "a" * 40, "m.gguf", 1, "a" * 64, None, None, "llama", True, False, 1)

    def test_saf_import_validates_gguf_sha_and_atomic_destination(self):
        source = self.root / "picked.gguf"
        source.write_bytes(self.payload)
        self.assertEqual(validate_gguf_header(source, self.digest)["version"], 3)
        store = QuotaStore(self.root / "private", 1024 * 1024)
        destination = import_saf_file(source, store, "repo/model.gguf", self.digest)
        self.assertEqual(destination.read_bytes(), self.payload)
        with self.assertRaises(ModelTransferError):
            validate_gguf_header(source, "0" * 64)

    def test_saf_rejects_bad_magic_and_traversal(self):
        bad = self.root / "bad.gguf"
        bad.write_bytes(b"NOPE" + b"\0" * 20)
        with self.assertRaises(ModelTransferError):
            validate_gguf_header(bad)
        store = QuotaStore(self.root / "private", 1024)
        with self.assertRaises(ModelTransferError):
            import_saf_file(self.root / "missing", store, "../escape.gguf")


if __name__ == "__main__":
    unittest.main()
