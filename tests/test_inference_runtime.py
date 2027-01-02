import unittest

from chatcore.inference_runtime import (
    Backend, BackendRouter, CpuReferenceEngine, FakeInferenceEngine, InferenceError,
    RuntimeProfile, SessionState, benchmark_cpu, preflight,
)


class InferenceRuntimeTests(unittest.TestCase):
    def profile(self):
        return RuntimeProfile("m", "s24-ultra", 8 * 1024**3, 4096, 4, 128)

    def test_domain_contract_has_no_provider_dependency(self):
        engine = FakeInferenceEngine(["a", "b"])
        engine.load("m")
        self.assertEqual(list(engine.stream("hello")), ["a", "b"])
        self.assertEqual(engine.state, SessionState.LOADED)

    def test_invalid_model_and_unloaded_generation_fail_closed(self):
        engine = FakeInferenceEngine()
        with self.assertRaises(InferenceError): list(engine.stream("x"))
        with self.assertRaises(InferenceError): engine.load("m", valid=False)

    def test_cancel_pause_release_and_recovery(self):
        engine = FakeInferenceEngine(["a", "b", "c"])
        engine.load("m")
        engine.cancel()
        self.assertEqual(list(engine.stream("x")), [])
        engine.load("m")
        engine.pause()
        self.assertEqual(list(engine.stream("x")), [])
        engine.release()
        with self.assertRaises(InferenceError): engine.load("m")

    def test_preflight_rejects_context_and_ram(self):
        profile = self.profile()
        self.assertFalse(preflight(profile, 1_000_000, 4096, 8 * 1024**3).accepted)
        self.assertFalse(preflight(profile, 1_000_000, 1, 1).accepted)
        self.assertTrue(preflight(profile, 1_000_000, 100, 8 * 1024**3).accepted)

    def test_profile_rejects_dangerous_mlock_and_invalid_bounds(self):
        self.assertIn("mlock_requires_mmap", RuntimeProfile("m", "d", 1, 512, 1, 16, use_mmap=False, use_mlock=True).validate())
        self.assertIn("context_tokens", RuntimeProfile("m", "d", 1, 1, 1, 16).validate())

    def test_backend_router_falls_back_to_cpu(self):
        cpu = FakeInferenceEngine()
        engine, backend, reason = BackendRouter(cpu).select(Backend.VULKAN)
        self.assertIs(engine, cpu); self.assertEqual(backend, Backend.CPU); self.assertIn("fallback", reason)

    def test_cpu_reference_is_deterministic(self):
        first = CpuReferenceEngine(); first.load("m")
        second = CpuReferenceEngine(); second.load("m")
        self.assertEqual(list(first.stream("same")), list(second.stream("same")))

    def test_benchmark_reports_cpu_metrics(self):
        result = benchmark_cpu(FakeInferenceEngine(), repeat=5)
        self.assertEqual(result.backend, "cpu")
        self.assertGreaterEqual(result.p95_ms, result.p50_ms)
        self.assertGreater(result.tokens_per_second, 0)

    def test_android_jni_lifecycle_symbols_and_domain_contract_exist(self):
        root = __import__("pathlib").Path(__file__).resolve().parents[1]
        cpp = (root / "gamebuilder/android/app/src/main/cpp/chatplus_llama_jni.cpp").read_text()
        contract = (root / "android/app/src/main/java/io/github/mojealterego/chatplus/domain/inference/InferenceEngine.kt").read_text()
        self.assertIn("nativeCancel", cpp)
        self.assertIn("g_cancel_requested", cpp)
        self.assertIn("fun release", contract)
        self.assertIn("fun stream", contract)


if __name__ == "__main__": unittest.main()
