#!/usr/bin/env python3
"""Deterministic CPU reference benchmark; hardware telemetry is never fabricated."""
from __future__ import annotations

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chatcore.inference_runtime import CpuReferenceEngine, benchmark_cpu


def main() -> int:
    result = benchmark_cpu(CpuReferenceEngine(), repeat=20)
    print(json.dumps({"format": "chatplus-inference-benchmark-v1", "result": result.__dict__, "status": "PASS-SIM"}, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
