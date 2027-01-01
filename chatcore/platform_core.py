"""Chat+ platform core: architecture, contracts, reliability and observability."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from math import ceil
from typing import Any, Callable, Generic, Iterable, Mapping, Protocol, TypeVar

T = TypeVar("T")


class ArchitectureLayer(str, Enum):
    DOMAIN = "domain"
    APPLICATION = "application/use-cases"
    DATA = "data/adapters"
    PLATFORM = "platform"
    UI = "ui"


ARCHITECTURE_MODULES = {
    layer.value: tuple(names) for layer, names in {
        ArchitectureLayer.DOMAIN: ("models", "policies", "errors"),
        ArchitectureLayer.APPLICATION: ("use_cases", "orchestration", "queue"),
        ArchitectureLayer.DATA: ("repositories", "providers", "serialization"),
        ArchitectureLayer.PLATFORM: ("android", "network", "storage", "telemetry"),
        ArchitectureLayer.UI: ("screens", "state", "navigation"),
    }.items()
}


class InferenceEngine(Protocol):
    def generate(self, prompt: str, *, max_tokens: int = 512) -> Iterable[str]: ...
    def cancel(self, request_id: str) -> None: ...

class ModelRepository(Protocol):
    def get(self, model_id: str) -> Mapping[str, Any] | None: ...
    def list(self) -> Iterable[Mapping[str, Any]]: ...

class AgentRuntime(Protocol):
    def run(self, task_id: str, brief: str) -> Mapping[str, Any]: ...
    def cancel(self, task_id: str) -> None: ...

class ToolExecutor(Protocol):
    def execute(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]: ...

class MessagingProvider(Protocol):
    def send(self, conversation_id: str, text: str, idempotency_key: str) -> Mapping[str, Any]: ...

class ObjectStorage(Protocol):
    def put(self, key: str, content: bytes) -> str: ...
    def get(self, key: str) -> bytes: ...


CONTRACT_NAMES = ("InferenceEngine", "ModelRepository", "AgentRuntime", "ToolExecutor", "MessagingProvider", "ObjectStorage")


class UiStatus(str, Enum):
    IDLE = "Idle"
    LOADING = "Loading"
    SUCCESS = "Success"
    EMPTY = "Empty"
    ERROR = "Error"
    CANCELLED = "Cancelled"
    OFFLINE = "Offline"


@dataclass(frozen=True)
class UiState(Generic[T]):
    status: UiStatus
    value: T | None = None
    error: str | None = None
    request_id: str | None = None

    def __post_init__(self) -> None:
        if self.status is UiStatus.SUCCESS and self.error is not None:
            raise ValueError("Success nie może mieć error")
        if self.status is UiStatus.ERROR and not self.error:
            raise ValueError("Error wymaga bezpiecznego komunikatu")
        if self.status is UiStatus.EMPTY and self.value not in (None, [], {}, ""):
            raise ValueError("Empty nie może zawierać danych")


class FailureKind(str, Enum):
    OFFLINE = "offline"
    TIMEOUT = "timeout"
    RATE_LIMITED = "429"
    SERVER = "5xx"
    NO_SPACE = "no_space"
    NO_MEMORY = "no_memory"
    CANCELLED = "cancelled"
    CONFLICT = "conflict"
    INVALID = "invalid"


@dataclass(frozen=True)
class PlatformFailure(Exception):
    kind: FailureKind
    message: str
    retryable: bool
    retry_after_ms: int | None = None


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_ms: int = 250
    max_delay_ms: int = 10_000

    def delay_ms(self, attempt: int) -> int:
        if attempt < 1:
            raise ValueError("attempt musi być dodatni")
        return min(self.max_delay_ms, self.base_delay_ms * (2 ** (attempt - 1)))


def run_with_retry(operation: Callable[[], T], policy: RetryPolicy = RetryPolicy(), sleep: Callable[[float], None] = time.sleep) -> T:
    if policy.max_attempts < 1:
        raise ValueError("max_attempts musi być dodatnie")
    for attempt in range(1, policy.max_attempts + 1):
        try:
            return operation()
        except PlatformFailure as failure:
            if not failure.retryable or attempt == policy.max_attempts:
                raise
            delay = failure.retry_after_ms if failure.retry_after_ms is not None else policy.delay_ms(attempt)
            sleep(delay / 1000)
    raise AssertionError("nieosiągalne")


def idempotency_key(namespace: str, operation_id: str, payload: Mapping[str, Any]) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9._-]{1,63}", namespace):
        raise ValueError("nieprawidłowa przestrzeń idempotencji")
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return f"{namespace}:{hashlib.sha256(f'{namespace}\0{operation_id}\0{canonical}'.encode()).hexdigest()}"


class OperationState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CONFLICT = "conflict"


@dataclass
class QueueOperation:
    operation_id: str
    kind: str
    payload: dict[str, Any]
    sequence: int
    state: OperationState = OperationState.PENDING
    attempts: int = 0
    result: dict[str, Any] | None = None
    error: str | None = None
    idempotency: str = ""


class ConflictPolicy(str, Enum):
    KEEP_LOCAL = "keep_local"
    KEEP_REMOTE = "keep_remote"
    MARK_CONFLICT = "mark_conflict"


class OfflineQueue:
    def __init__(self, max_items: int = 1000) -> None:
        if max_items < 1:
            raise ValueError("max_items musi być dodatnie")
        self.max_items = max_items
        self._items: dict[str, QueueOperation] = {}
        self._sequence = 0

    def enqueue(self, kind: str, payload: Mapping[str, Any], operation_id: str | None = None) -> QueueOperation:
        if not re.fullmatch(r"[a-z][a-z0-9._-]{1,63}", kind):
            raise ValueError("nieprawidłowy typ operacji")
        operation_id = operation_id or uuid.uuid4().hex
        if operation_id in self._items:
            return self._items[operation_id]
        if len(self._items) >= self.max_items:
            raise PlatformFailure(FailureKind.NO_SPACE, "kolejka osiągnęła limit", False)
        self._sequence += 1
        item = QueueOperation(operation_id, kind, dict(payload), self._sequence, idempotency=idempotency_key("queue", operation_id, payload))
        self._items[operation_id] = item
        return item

    def pending(self) -> list[QueueOperation]:
        return sorted((x for x in self._items.values() if x.state is OperationState.PENDING), key=lambda x: x.sequence)

    def process(self, sender: Callable[[QueueOperation], Mapping[str, Any]], limit: int | None = None) -> list[QueueOperation]:
        processed = []
        for item in self.pending()[:limit]:
            item.state = OperationState.RUNNING
            item.attempts += 1
            try:
                item.result = dict(sender(item))
                item.state, item.error = OperationState.SUCCEEDED, None
            except PlatformFailure as failure:
                item.error = failure.message
                item.state = OperationState.PENDING if failure.retryable else OperationState.FAILED
            processed.append(item)
        return processed

    def resolve(self, operation_id: str, policy: ConflictPolicy, remote: Mapping[str, Any] | None = None) -> QueueOperation:
        item = self._items[operation_id]
        if policy is ConflictPolicy.MARK_CONFLICT:
            item.state, item.error = OperationState.CONFLICT, "konflikt wymaga jawnego rozstrzygnięcia"
        elif policy is ConflictPolicy.KEEP_REMOTE:
            item.state, item.result = OperationState.SUCCEEDED, dict(remote or {})
        else:
            item.state = OperationState.PENDING
        return item


class RedactingFormatter(logging.Formatter):
    patterns = (
        (re.compile(r"(?i)(bearer\s+)[^\s,;]+"), r"\1[redacted]"),
        (re.compile(r"(?i)((?:token|password|passwd|api[_-]?key|secret)[=: ]+)[^\s,;]+"), r"\1[redacted]"),
        (re.compile(r"(?<!\d)(?:\+?\d[\d ()-]{8,}\d)(?!\d)"), "[phone-redacted]"),
    )

    def format(self, record: logging.LogRecord) -> str:
        value = super().format(record)
        for pattern, replacement in self.patterns:
            value = pattern.sub(replacement, value)
        return value


def redacted_message(message: str, *, secret_values: Iterable[str] = ()) -> str:
    for secret in secret_values:
        if secret:
            message = message.replace(secret, "[redacted]")
    for pattern, replacement in RedactingFormatter.patterns:
        message = pattern.sub(replacement, message)
    return message


@dataclass
class Metrics:
    samples: dict[str, list[float]] = field(default_factory=dict)
    gauges: dict[str, float] = field(default_factory=dict)
    counters: dict[str, int] = field(default_factory=dict)

    def observe(self, name: str, value: float) -> None:
        if not re.fullmatch(r"[a-z][a-z0-9_.-]{1,127}", name) or value < 0:
            raise ValueError("nieprawidłowa metryka")
        self.samples.setdefault(name, []).append(float(value))

    def count(self, name: str, increment: int = 1) -> None:
        if increment < 0:
            raise ValueError("counter nie może maleć")
        self.counters[name] = self.counters.get(name, 0) + increment

    def gauge(self, name: str, value: float) -> None:
        self.gauges[name] = float(value)

    @staticmethod
    def _percentile(values: list[float], percentile: int) -> float | None:
        if not values:
            return None
        return sorted(values)[min(len(values) - 1, ceil(len(values) * percentile / 100) - 1)]

    def snapshot(self) -> dict[str, Any]:
        return {f"p{p}": {k: self._percentile(v, p) for k, v in sorted(self.samples.items())} for p in (50, 95, 99)} | {"gauges": dict(sorted(self.gauges.items())), "counters": dict(sorted(self.counters.items()))}


FAULT_SCENARIOS = ("offline", "timeout", "429", "5xx", "interrupted_download", "no_space", "no_memory", "conflict", "process_restart")


class FaultSimulator:
    def __init__(self, scenario: str) -> None:
        if scenario not in FAULT_SCENARIOS:
            raise ValueError(f"nieznany scenariusz: {scenario}")
        self.scenario = scenario

    def run(self, operation: Callable[[], T]) -> T:
        mapping = {"offline": FailureKind.OFFLINE, "timeout": FailureKind.TIMEOUT, "429": FailureKind.RATE_LIMITED, "5xx": FailureKind.SERVER, "interrupted_download": FailureKind.TIMEOUT, "no_space": FailureKind.NO_SPACE, "no_memory": FailureKind.NO_MEMORY, "conflict": FailureKind.CONFLICT, "process_restart": FailureKind.CANCELLED}
        raise PlatformFailure(mapping[self.scenario], f"symulacja: {self.scenario}", self.scenario in {"offline", "timeout", "429", "5xx", "interrupted_download"})


TEST_PYRAMID = {"unit": {"required": True, "command": "python3 -m unittest"}, "contract": {"required": True, "command": "python3 -m unittest"}, "integration": {"required": True, "command": "tools/verify_chatplus.sh"}, "instrumentation": {"required": True, "command": "Android instrumentation (HIL)"}, "e2e": {"required": True, "command": "Android E2E (HIL)"}}


def validate_platform_contract() -> dict[str, Any]:
    errors = []
    if len(set(CONTRACT_NAMES)) != 6:
        errors.append("duplikat kontraktu")
    if len(FAULT_SCENARIOS) != 9:
        errors.append("niepełny katalog symulatorów")
    if not all(name in TEST_PYRAMID for name in ("unit", "contract", "integration", "instrumentation", "e2e")):
        errors.append("niepełna piramida testów")
    return {"format": "chatplus-platform-gate-v1", "architecture_layers": list(ARCHITECTURE_MODULES), "contracts": list(CONTRACT_NAMES), "fault_scenarios": list(FAULT_SCENARIOS), "test_pyramid": TEST_PYRAMID, "errors": errors, "status": "PASS" if not errors else "FAIL"}
