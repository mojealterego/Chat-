#!/usr/bin/env python3
"""Deterministic source/build fingerprint for Omega Supply-Chain."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import argparse
from pathlib import Path

MANIFEST = "supply-chain/reproducible-build.json"
DEFAULT_EXCLUDES = {".git", "build", ".gradle", "__pycache__", ".pytest_cache"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_inventory(root: Path, paths: list[str]) -> list[dict]:
    result = []
    for relative in sorted(paths):
        path = root / relative
        if not path.is_file() or any(part in DEFAULT_EXCLUDES for part in path.parts):
            raise ValueError(f"brak lub wykluczony plik wejściowy: {relative}")
        data = path.read_bytes()
        result.append({"path": relative, "bytes": len(data), "sha256": sha256(data)})
    return result


def tool_version(command: str) -> str:
    try:
        result = subprocess.run([command, "--version"], check=False,
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return "UNAVAILABLE"
    output = (result.stdout or result.stderr).splitlines()
    return output[0].strip() if output else "UNAVAILABLE"


def git_head(root: Path) -> str:
    try:
        result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                check=True, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"
    return result.stdout.strip()


def create_manifest(root: Path, paths: list[str], lock_path: str) -> dict:
    inventory = file_inventory(root, paths)
    lock = root / lock_path
    if not lock.is_file():
        raise ValueError(f"brak lockfile: {lock_path}")
    return {
        "schema": 1,
        "algorithm": "SHA-256",
        "source_commit": git_head(root),
        "inputs": inventory,
        "lockfile": {"path": lock_path, "sha256": sha256(lock.read_bytes())},
        "toolchain": {
            "python": platform.python_version(),
            "java": tool_version("java"),
            "gradle": tool_version("gradle"),
        },
        "reproducibility_policy": {
            "sorted_inputs": True,
            "normalized_json": True,
            "network_during_build": False,
            "timestamps_from_source": False,
        },
    }


def validate_manifest(root: Path, manifest: dict) -> dict:
    if manifest.get("schema") != 1 or manifest.get("algorithm") != "SHA-256":
        raise ValueError("nieobsługiwany manifest reproducible build")
    for item in manifest.get("inputs", []):
        path = root / item["path"]
        if not path.is_file() or sha256(path.read_bytes()) != item["sha256"]:
            raise ValueError(f"dryf wejścia: {item['path']}")
    lock = root / manifest["lockfile"]["path"]
    if sha256(lock.read_bytes()) != manifest["lockfile"]["sha256"]:
        raise ValueError("dryf lockfile")
    return {"inputs": len(manifest["inputs"]), "status": "PASS"}


def render(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


DEFAULT_INPUTS = [
    "build.gradle.kts",
    "android/app/build.gradle.kts",
    "gamebuilder/android/build.gradle.kts",
    "gamebuilder/android/app/build.gradle.kts",
    "gradle/wrapper/gradle-wrapper.properties",
    "gradlew",
    "settings.gradle.kts",
    "gamebuilder/android/settings.gradle.kts",
    "toolchain/omega-toolchain.lock.json",
    "tools/omega_toolchain.py",
    "tools/omega_network.py",
    "supply-chain/dependencies.json",
    "supply-chain/omega-lock.json",
    "tools/omega_supply_chain.py",
    "tools/omega_materialize.py",
    "tools/omega_repositories.py",
    "tools/supply_chain_gate.py",
    "supply-chain/keys/junit-marc-philipp.asc",
    "supply-chain/keys/kotlin-jetbrains.asc",
    "tools/omega_repro_build.py",
    "chatcore/platform_core.py",
    "tools/omega_platform_gate.py",
    "tests/test_platform_core.py",
    "chatcore/model_download.py",
    "tests/test_model_download.py",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelManifest.kt",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelLicensePolicy.kt",
    "android/app/src/main/java/io/github/mojealterego/chatplus/data/model/GgufSafImporter.kt",
    "chatcore/inference_runtime.py",
    "tests/test_inference_runtime.py",
    "tools/omega_inference_benchmark.py",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/inference/InferenceEngine.kt",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/inference/FakeInferenceEngine.kt",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/inference/InferencePreflight.kt",
    "android/app/src/main/java/io/github/mojealterego/chatplus/domain/inference/InferenceBackend.kt",
    "gamebuilder/android/app/src/main/cpp/chatplus_llama_jni.cpp",
    "gamebuilder/android/app/src/main/java/pl/mojealterego/chatplus/gamebuilder/ModelEngine.kt",
]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    path = args.root / MANIFEST
    try:
        if args.check:
            data = json.loads(path.read_text(encoding="utf-8"))
            result = validate_manifest(args.root, data)
        else:
            data = create_manifest(args.root, DEFAULT_INPUTS, "supply-chain/omega-lock.json")
            path.parent.mkdir(parents=True, exist_ok=True)
            if args.write:
                path.write_text(render(data), encoding="utf-8")
            result = {"inputs": len(data["inputs"]), "status": "PASS"}
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Reproducible-build error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
