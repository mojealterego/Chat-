#!/usr/bin/env python3
"""Omega Toolchain: reproducible Gradle, Java and Android SDK bootstrapper.

This is an independent, fail-closed wrapper around distribution archives. It
does not silently use a system Gradle/JDK/SDK when the pinned toolchain is
missing. Every archive is downloaded to a content-addressed cache, checked for
size, SHA-256 and (for Google SDK archives) the official repository SHA-1, then
atomically installed with archive path traversal protection.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

MAX_ARCHIVE_BYTES = 2 * 1024 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "toolchain/omega-toolchain.lock.json"


class ToolchainError(RuntimeError):
    pass


def load_lock(root: Path = ROOT) -> dict:
    lock = json.loads((root / "toolchain/omega-toolchain.lock.json").read_text(encoding="utf-8"))
    if lock.get("schema") != 1 or lock.get("format") != "omega-toolchain-lock-v1":
        raise ToolchainError("nieobsługiwany lockfile Omega Toolchain")
    return lock


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha1(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_record(record: dict) -> None:
    url = record.get("url", "")
    digest = record.get("sha256", "")
    if not url.startswith("https://"):
        raise ToolchainError("narzędzie toolchain wymaga HTTPS")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
        raise ToolchainError("lockfile wymaga SHA-256")
    if type(record.get("size")) is not int or record["size"] <= 0:
        raise ToolchainError("lockfile wymaga dodatniego rozmiaru")


def records(lock: dict) -> list[tuple[str, dict]]:
    result = [("java", lock["java"]), ("gradle", lock["gradle"])]
    result.extend((package["id"], package) for package in lock["android_sdk"]["packages"])
    for name, record in result:
        validate_record(record)
    return result


def cache_root(root: Path) -> Path:
    value = os.environ.get("OMEGA_TOOLCHAIN_HOME")
    return Path(value) if value else root / ".omega/toolchains"


def cache_path(root: Path, record: dict) -> Path:
    return cache_root(root) / "cache" / record["sha256"][:2] / record["sha256"]


def download(record: dict, target: Path, timeout: float = 60.0) -> Path:
    validate_record(record)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if target.stat().st_size == record["size"] and sha256(target) == record["sha256"]:
            if record.get("sha1") and sha1(target) != record["sha1"]:
                raise ToolchainError("cache ma niezgodny oficjalny SHA-1")
            return target
        target.unlink()
    parsed = urllib.parse.urlparse(record["url"])
    allowed = set(record.get("allowed_hosts", []))
    with tempfile.NamedTemporaryFile(prefix="omega-toolchain-", dir=str(target.parent), delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        request = urllib.request.Request(record["url"], headers={"User-Agent": "OmegaToolchain/1"})
        with urllib.request.urlopen(request, timeout=timeout) as response, temporary.open("wb") as output:
            final = urllib.parse.urlparse(response.geturl())
            if final.scheme != "https" or final.hostname not in allowed:
                raise ToolchainError("redirect do nieprzypiętego hosta toolchain")
            total = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_ARCHIVE_BYTES:
                    raise ToolchainError("archiwum toolchain przekracza limit")
                output.write(chunk)
    except (OSError, urllib.error.URLError) as exc:
        raise ToolchainError(f"pobranie {parsed.hostname} nieudane: {exc}") from exc
    try:
        if temporary.stat().st_size != record["size"]:
            raise ToolchainError("rozmiar pobranego archiwum różni się od lockfile")
        if sha256(temporary) != record["sha256"]:
            raise ToolchainError("SHA-256 pobranego archiwum różni się od lockfile")
        if record.get("sha1") and sha1(temporary) != record["sha1"]:
            raise ToolchainError("oficjalny SHA-1 pobranego archiwum różni się od lockfile")
        os.replace(temporary, target)
        return target
    finally:
        if temporary.exists():
            temporary.unlink()


def safe_member(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ToolchainError(f"niebezpieczna ścieżka w archiwum: {name}")
    return path


def extract_zip(source: Path, destination: Path) -> None:
    with zipfile.ZipFile(source) as archive:
        for info in archive.infolist():
            path = safe_member(info.filename)
            if info.is_dir():
                continue
            mode = (info.external_attr >> 16) & 0o170000
            if mode == stat.S_IFLNK:
                raise ToolchainError(f"symlink w archiwum: {info.filename}")
            target = destination.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
            target.chmod((info.external_attr >> 16) & 0o777 or 0o644)


def extract_tar(source: Path, destination: Path) -> None:
    with tarfile.open(source, "r:*") as archive:
        for info in archive.getmembers():
            path = safe_member(info.name)
            target = destination.joinpath(*path.parts)
            if info.isdev():
                raise ToolchainError(f"urządzenie w archiwum: {info.name}")
            if info.issym():
                if PurePosixPath(info.linkname).is_absolute():
                    raise ToolchainError(f"absolutny symlink w archiwum: {info.name}")
                resolved = posixpath.normpath(posixpath.join(str(path.parent), info.linkname))
                if resolved == ".." or resolved.startswith("../"):
                    raise ToolchainError(f"symlink wychodzi poza archiwum: {info.name}")
                target.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(info.linkname, target)
                continue
            if info.islnk():
                link = safe_member(info.linkname)
                source_link = destination.joinpath(*link.parts)
                if not source_link.is_file():
                    raise ToolchainError(f"hardlink wskazuje przed wcześniejszym plikiem: {info.name}")
                target.parent.mkdir(parents=True, exist_ok=True)
                os.link(source_link, target)
                continue
            if info.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif info.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                stream = archive.extractfile(info)
                if stream is None:
                    raise ToolchainError(f"brak danych pliku: {info.name}")
                with stream, target.open("wb") as output:
                    shutil.copyfileobj(stream, output)
                target.chmod(info.mode & 0o777 or 0o644)


def install_archive(name: str, record: dict, archive: Path, root: Path) -> Path:
    install_root = cache_root(root) / "installed"
    install_root.mkdir(parents=True, exist_ok=True)
    destination = install_root / name.replace(";", "_").replace(".", "_")
    marker = destination / ".omega-installed-sha256"
    if marker.is_file() and marker.read_text(encoding="ascii").strip() == record["sha256"]:
        return destination
    temporary = Path(tempfile.mkdtemp(prefix="omega-install-", dir=str(install_root)))
    try:
        if name == "java":
            extract_tar(archive, temporary)
        else:
            extract_zip(archive, temporary)
        if name == "gradle":
            candidates = list(temporary.glob("gradle-*/bin/gradle"))
        elif name == "java":
            candidates = list(temporary.glob("*/bin/java"))
        elif name == "cmdline-tools;17.0":
            candidates = list(temporary.glob("cmdline-tools/bin/sdkmanager")) + list(temporary.glob("*/bin/sdkmanager"))
        else:
            candidates = [temporary]
        if not candidates:
            raise ToolchainError(f"archiwum {name} nie zawiera oczekiwanego layoutu")
        if destination.exists():
            shutil.rmtree(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if name == "java":
            source = candidates[0].parent.parent
            shutil.move(str(source), str(destination))
        elif name == "gradle":
            source = candidates[0].parent.parent
            shutil.move(str(source), str(destination))
        elif name == "cmdline-tools;17.0":
            source = candidates[0].parent.parent
            shutil.move(str(source), str(destination))
        else:
            shutil.move(str(temporary), str(destination))
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(record["sha256"] + "\n", encoding="ascii")
        return destination
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def plan(root: Path = ROOT) -> dict:
    lock = load_lock(root)
    entries = []
    for name, record in records(lock):
        path = cache_path(root, record)
        entries.append({"id": name, "version": record.get("version"),
                        "sha256": record["sha256"],
                        "cached": path.is_file() and path.stat().st_size == record["size"],
                        "installed": False})
    return {"schema": 1, "platform": lock["platform"], "entries": entries,
            "java": lock["java"]["version"], "gradle": lock["gradle"]["version"],
            "android_api": 37, "status": "PASS"}


def bootstrap(root: Path = ROOT, timeout: float = 60.0) -> dict:
    lock = load_lock(root)
    installed = {}
    for name, record in records(lock):
        archive = download(record, cache_path(root, record), timeout)
        installed[name] = str(install_archive(name, record, archive, root))
    sdk = cache_root(root) / "sdk"
    sdk.mkdir(parents=True, exist_ok=True)
    for name in ("cmdline-tools;17.0", "platforms;android-37.0", "build-tools;37.0.0"):
        source = Path(installed[name])
        if name.startswith("cmdline-tools"):
            target = sdk / "cmdline-tools" / "latest"
        elif name.startswith("platforms"):
            target = sdk / "platforms" / "android-37"
        else:
            target = sdk / "build-tools" / "37.0.0"
        if not target.exists():
            if name.startswith(("platforms", "build-tools")):
                nested = next(source.glob("android-*"), None)
                if nested is not None:
                    source = nested
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, target)
    return {"status": "PASS", "java": installed["java"], "gradle": installed["gradle"],
            "android_sdk": str(sdk), "api": 37}


def execute_gradle(root: Path, argv: list[str]) -> int:
    lock = load_lock(root)
    gradle_record = lock["gradle"]
    installed = cache_root(root) / "installed" / "gradle"
    executable = installed / "bin/gradle"
    if not executable.is_file():
        raise ToolchainError("brak Omega Gradle; uruchom `python3 tools/omega_toolchain.py bootstrap`")
    java = cache_root(root) / "installed" / "java/bin/java"
    if not java.is_file():
        raise ToolchainError("brak Omega Java; uruchom `python3 tools/omega_toolchain.py bootstrap`")
    env = dict(os.environ)
    env["JAVA_HOME"] = str(java.parent.parent)
    env["ANDROID_HOME"] = str(cache_root(root) / "sdk")
    env["ANDROID_SDK_ROOT"] = env["ANDROID_HOME"]
    return subprocess.call([str(executable), *argv], cwd=root, env=env)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "plan", "bootstrap", "exec-gradle"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            print(json.dumps({"records": len(records(load_lock(args.root))), "status": "PASS"}, sort_keys=True))
        elif args.command == "plan":
            print(json.dumps(plan(args.root), sort_keys=True))
        elif args.command == "bootstrap":
            print(json.dumps(bootstrap(args.root, args.timeout), sort_keys=True))
        else:
            return execute_gradle(args.root, args.args)
        return 0
    except (OSError, ValueError, KeyError, TypeError, ToolchainError) as exc:
        print(f"Omega Toolchain error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
