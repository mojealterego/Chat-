"""Kontrakt modelu lokalnego GGUF: weryfikacja przed uzyciem.

Zasady (docs/GAME-BUILDER-SCALENIE.md, punkt 3):
- wagi modelu NIE sa w repozytorium i nie pobieramy ich automatycznie;
  uzytkownik wskazuje plik GGUF na urzadzeniu,
- przed pierwszym uzyciem plik przechodzi walidacje: naglowek GGUF
  i suma SHA-256 zgodna z rejestrem (ochrona przed podmienionym/
  uszkodzonym plikiem i zlosliwymi szablonami w metadanych),
- inferencja docelowo llama.cpp (MIT, intake w rejestrze) przez
  mmap, CPU KleidiAI jako tor domyslny na ARM64, gramatyka GBNF
  z grammar.py; kod llama.cpp nie jest tu kopiowany.
"""
import hashlib
import pathlib
from dataclasses import dataclass

GGUF_MAGIC = b"GGUF"


@dataclass(frozen=True)
class ModelSpec:
    name: str
    path: str
    sha256: str          # oczekiwana suma z rejestru modeli
    license: str         # licencja wag, np. Apache-2.0 / MIT
    context_tokens: int = 4096
    mmap: bool = True
    backend: str = "cpu-kleidiai"   # tor domyslny; NPU/Vulkan opcjonalnie


@dataclass
class ModelCheck:
    ok: bool
    errors: list
    size_bytes: int = 0
    sha256: str = ""


def sha256_file(path, chunk=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_gguf(spec):
    """Sprawdza plik modelu wg kontraktu; nie laduje wag do pamieci."""
    errors = []
    path = pathlib.Path(spec.path)
    if not path.is_file():
        return ModelCheck(False, [f"brak pliku modelu: {spec.path}"])
    size = path.stat().st_size
    if size < 1024:
        errors.append(f"plik modelu podejrzanie maly: {size} B")
    with open(path, "rb") as fh:
        magic = fh.read(4)
    if magic != GGUF_MAGIC:
        errors.append("brak naglowka GGUF (to nie jest model GGUF)")
    actual = sha256_file(path)
    if spec.sha256 and actual.lower() != spec.sha256.lower():
        errors.append("SHA-256 niezgodne z rejestrem modeli "
                      "(plik podmieniony/uszkodzony — nie uzywac)")
    if not spec.license:
        errors.append("brak licencji wag w rejestrze — nie uzywac")
    return ModelCheck(not errors, errors, size, actual)
