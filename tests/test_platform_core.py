import unittest

from chatcore.platform_core import (
    ConflictPolicy, FaultSimulator, FailureKind, Metrics, OfflineQueue, OperationState,
    PlatformFailure, RetryPolicy, UiState, UiStatus, idempotency_key, redacted_message,
    run_with_retry, validate_platform_contract,
)


class PlatformCoreTests(unittest.TestCase):
    def test_gate_contains_all_architecture_contracts_and_faults(self):
        report = validate_platform_contract()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(len(report["contracts"]), 6)
        self.assertEqual(len(report["fault_scenarios"]), 9)

    def test_ui_state_invariants(self):
        self.assertEqual(UiState(UiStatus.IDLE).status, UiStatus.IDLE)
        with self.assertRaises(ValueError):
            UiState(UiStatus.ERROR)
        with self.assertRaises(ValueError):
            UiState(UiStatus.SUCCESS, error="x")

    def test_retry_is_bounded_and_exponential(self):
        self.assertEqual(RetryPolicy().delay_ms(3), 1000)
        attempts = []
        def operation():
            attempts.append(1)
            if len(attempts) < 3:
                raise PlatformFailure(FailureKind.TIMEOUT, "timeout", True)
            return "ok"
        self.assertEqual(run_with_retry(operation, RetryPolicy(base_delay_ms=0), lambda _: None), "ok")
        self.assertEqual(len(attempts), 3)

    def test_idempotency_is_deterministic_and_payload_bound(self):
        first = idempotency_key("chat", "op-1", {"text": "a", "n": 1})
        self.assertEqual(first, idempotency_key("chat", "op-1", {"n": 1, "text": "a"}))
        self.assertNotEqual(first, idempotency_key("chat", "op-1", {"text": "b", "n": 1}))

    def test_offline_queue_replays_and_deduplicates(self):
        queue = OfflineQueue(max_items=2)
        item = queue.enqueue("message.send", {"text": "hello"}, "id-1")
        self.assertIs(item, queue.enqueue("message.send", {"text": "changed"}, "id-1"))
        processed = queue.process(lambda operation: {"idempotency": operation.idempotency})
        self.assertEqual(processed[0].state, OperationState.SUCCEEDED)
        conflict = queue.enqueue("message.send", {"text": "second"}, "id-2")
        queue.resolve(conflict.operation_id, ConflictPolicy.MARK_CONFLICT)
        self.assertEqual(conflict.state, OperationState.CONFLICT)

    def test_queue_rejects_overflow(self):
        queue = OfflineQueue(max_items=1)
        queue.enqueue("message.send", {"text": "a"}, "id-1")
        with self.assertRaises(PlatformFailure):
            queue.enqueue("message.send", {"text": "b"}, "id-2")

    def test_redaction_removes_secret_token_and_phone(self):
        output = redacted_message("token=abc password: xyz call +48 518 873 940", secret_values=["xyz"])
        self.assertNotIn("abc", output)
        self.assertNotIn("xyz", output)
        self.assertNotIn("518", output)

    def test_metrics_produce_percentiles_and_counters(self):
        metrics = Metrics()
        for value in (1, 2, 3, 4, 5):
            metrics.observe("request.latency_ms", value)
        metrics.count("request.success")
        self.assertEqual(metrics.snapshot()["p95"]["request.latency_ms"], 5)
        self.assertEqual(metrics.snapshot()["counters"]["request.success"], 1)

    def test_all_fault_simulators_fail_closed(self):
        for scenario in validate_platform_contract()["fault_scenarios"]:
            with self.assertRaises(PlatformFailure):
                FaultSimulator(scenario).run(lambda: "never")


if __name__ == "__main__":
    unittest.main()
