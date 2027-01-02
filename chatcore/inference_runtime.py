"""Provider-neutral local inference runtime and CPU verification harness."""
from __future__ import annotations

import hashlib
import statistics
import time
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Iterable, Iterator


class InferenceError(RuntimeError):
    pass


class Backend(str, Enum):
    CPU = "cpu"
    VULKAN = "vulkan"


class SessionState(str, Enum):
    IDLE = "idle"
    LOADED = "loaded"
    GENERATING = "generating"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    RELEASED = "released"
    FAILED = "failed"


@dataclass(frozen=True)
class RuntimeProfile:
    model_id: str
    device_id: str
    ram_bytes: int
    context_tokens: int
    threads: int
    batch_size: int
    gpu_layers: int = 0
    use_mmap: bool = True
    use_mlock: bool = False

    def validate(self) -> list[str]:
        errors = []
        if self.ram_bytes <= 0: errors.append("ram_bytes")
        if not 512 <= self.context_tokens <= 131072: errors.append("context_tokens")
        if not 1 <= self.threads <= 64: errors.append("threads")
        if not 16 <= self.batch_size <= 4096: errors.append("batch_size")
        if self.gpu_layers < 0: errors.append("gpu_layers")
        if self.use_mlock and not self.use_mmap: errors.append("mlock_requires_mmap")
        return errors


@dataclass(frozen=True)
class Preflight:
    context_tokens: int
    estimated_kv_bytes: int
    estimated_working_bytes: int
    available_ram_bytes: int
    accepted: bool
    reason: str


def preflight(profile: RuntimeProfile, model_bytes: int, prompt_tokens: int, available_ram_bytes: int) -> Preflight:
    if profile.validate() or model_bytes <= 0 or prompt_tokens < 0 or available_ram_bytes < 0:
        return Preflight(profile.context_tokens, 0, 0, available_ram_bytes, False, "invalid runtime/model parameters")
    if prompt_tokens >= profile.context_tokens:
        return Preflight(profile.context_tokens, 0, 0, available_ram_bytes, False, "prompt exceeds context limit")
    # Conservative CPU estimate: 2 bytes per KV element, two projections, plus 25% headroom.
    kv = profile.context_tokens * max(1, profile.batch_size) * 2 * 2
    working = int((model_bytes + kv) * 1.25)
    accepted = working <= available_ram_bytes
    return Preflight(profile.context_tokens, kv, working, available_ram_bytes, accepted,
                     "ok" if accepted else "insufficient RAM for model/context configuration")


class FakeInferenceEngine:
    """Deterministic engine for use-cases, UI states and fault tests."""
    def __init__(self, tokens: Iterable[str] = ("Omega", " CPU", " ready")) -> None:
        self.tokens = tuple(tokens)
        self.state = SessionState.IDLE
        self.loaded_model: str | None = None
        self.cancelled = False
        self.paused = False

    def load(self, model_id: str, *, valid: bool = True) -> None:
        if not valid: self.state = SessionState.FAILED; raise InferenceError("model validation failed")
        if self.state is SessionState.RELEASED: raise InferenceError("engine released")
        self.loaded_model, self.state = model_id, SessionState.LOADED
        self.cancelled, self.paused = False, False

    def stream(self, prompt: str, max_tokens: int = 32) -> Iterator[str]:
        if self.loaded_model is None or self.state is SessionState.RELEASED: raise InferenceError("model is not loaded")
        if not prompt or max_tokens <= 0: raise InferenceError("invalid prompt or token limit")
        self.state = SessionState.GENERATING
        for token in self.tokens[:max_tokens]:
            if self.cancelled: self.state = SessionState.CANCELLED; return
            while self.paused:
                self.state = SessionState.PAUSED
                return
            yield token
        self.state = SessionState.LOADED

    def cancel(self) -> None:
        self.cancelled = True

    def pause(self) -> None:
        self.paused = True

    def resume(self) -> None:
        self.paused = False

    def release(self) -> None:
        self.loaded_model, self.state = None, SessionState.RELEASED


class CpuReferenceEngine(FakeInferenceEngine):
    """No-weight CPU backend: deterministic proof harness, never fake LLM output."""
    def stream(self, prompt: str, max_tokens: int = 32) -> Iterator[str]:
        if not prompt.strip(): raise InferenceError("empty prompt")
        seed = hashlib.sha256(prompt.encode()).hexdigest()[:8]
        self.tokens = ("[CPU-REFERENCE", f" seed={seed}", "]")
        return super().stream(prompt, max_tokens)


class BackendRouter:
    def __init__(self, cpu: FakeInferenceEngine, vulkan: FakeInferenceEngine | None = None) -> None:
        self.cpu, self.vulkan = cpu, vulkan

    def select(self, requested: Backend) -> tuple[FakeInferenceEngine, Backend, str]:
        if requested is Backend.VULKAN and self.vulkan is not None:
            return self.vulkan, Backend.VULKAN, "Vulkan backend selected"
        return self.cpu, Backend.CPU, "CPU fallback selected"


@dataclass(frozen=True)
class BenchmarkResult:
    backend: str
    ttft_ms: float
    tokens_per_second: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    ram_peak_bytes: int
    thermal_status: str
    energy_mwh: float | None


def benchmark_cpu(engine: FakeInferenceEngine, repeat: int = 5) -> BenchmarkResult:
    if repeat < 1: raise ValueError("repeat must be positive")
    engine.load("cpu-reference")
    durations, token_counts = [], []
    for index in range(repeat):
        start = time.perf_counter()
        tokens = list(engine.stream(f"benchmark-{index}"))
        elapsed = (time.perf_counter() - start) * 1000
        durations.append(elapsed); token_counts.append(len(tokens))
    durations.sort()
    percentile = lambda p: durations[min(len(durations) - 1, max(0, int(len(durations) * p / 100) - 1))]
    total_seconds = sum(durations) / 1000
    return BenchmarkResult("cpu", durations[0], sum(token_counts) / max(total_seconds, 1e-9), percentile(50), percentile(95), percentile(99), 0, "UNMEASURED_HOST", None)
