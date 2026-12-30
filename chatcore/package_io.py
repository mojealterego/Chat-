"""Import/eksport projektow .oxg/.oxa (kontrakt plikow Android SAF).

Paczka = ZIP z manifestem (oxg-manifest.json / oxa-manifest.json)
zawierajacym SHA-256 kazdego pliku. Import fail-closed: weryfikacja
manifestu i hashy PRZED zapisem do ProjectStore; path traversal,
duplikaty, pliki spoza manifestu i przekroczone limity odrzucaja
cala paczke. Eksport deterministyczny (stala data ZIP, sortowane
nazwy). Android: PackageIo.kt (SAF CreateDocument/OpenDocument,
ta sama weryfikacja). Pelne paczki wydania buduja gamebuilder/oxg.py
i appbuilder/package.py — import przyjmuje tez je (wpis game.json /
app.json + manifest), eksport z aplikacji jest minimalny.
"""
import hashlib
import io
import json
import zipfile

from chatcore.project_store import validate_ir

ZIP_DATE = (2026, 12, 30, 0, 0, 0)
MAX_PACKAGE_BYTES = 50_000_000
MAX_ENTRIES = 500
KINDS = {
    "game": {"ext": ".oxg", "manifest": "oxg-manifest.json",
             "entry": "game.json"},
    "app": {"ext": ".oxa", "manifest": "oxa-manifest.json",
            "entry": "app.json"},
}


def export_package(kind: str, raw_json: str) -> bytes:
    """Deterministyczne bajty paczki z bieżącego JSON IR."""
    spec = KINDS[kind]
    doc = validate_ir(raw_json)
    files = {spec["entry"]: raw_json.encode("utf-8")}
    manifest = {
        "format": "oxg-cartridge" if kind == "game" else "oxa/1.0",
        "oxg_version": "1.0",
        "offline": True,
        "project": {"title": doc["project"]["title"],
                    "archetype": doc["project"].get("archetype", "")},
        "files": {name: hashlib.sha256(data).hexdigest()
                  for name, data in sorted(files.items())},
    }
    files[spec["manifest"]] = json.dumps(
        manifest, ensure_ascii=False, indent=2,
        sort_keys=True).encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    return buf.getvalue()


def verify_package(kind: str, data: bytes) -> list:
    """Lista bledow integralnosci (pusta = OK), bez zapisu czegokolwiek."""
    spec = KINDS[kind]
    if len(data) > MAX_PACKAGE_BYTES:
        return ["paczka za duza"]
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return ["nie jest poprawnym ZIP"]
    names = zf.namelist()
    errors = []
    if len(names) > MAX_ENTRIES:
        errors.append("za duzo plikow w paczce")
    if len(names) != len(set(names)):
        errors.append("zdublowane wpisy w paczce")
    for name in names:
        parts = name.split("/")
        if name.startswith(("/", "\\")) or ".." in parts or ":" in parts[0]:
            errors.append(f"niebezpieczna sciezka: {name}")
    if spec["manifest"] not in names:
        return errors + [f"brak {spec['manifest']}"]
    if spec["entry"] not in names:
        errors.append(f"brak {spec['entry']}")
    try:
        manifest = json.loads(zf.read(spec["manifest"]))
    except (KeyError, json.JSONDecodeError, RuntimeError):
        return errors + ["uszkodzony manifest"]
    if kind == "game" and not str(
            manifest.get("oxg_version", "")).startswith("1."):
        errors.append("nieobslugiwana wersja .oxg")
    if kind == "app" and manifest.get("format") != "oxa/1.0":
        errors.append("nieznany format .oxa")
    listed = manifest.get("files") or {}
    if spec["entry"] not in listed:
        errors.append("manifest nie obejmuje pliku projektu")
    for name, digest in listed.items():
        if name not in names:
            errors.append(f"manifest: brak pliku {name}")
        elif hashlib.sha256(zf.read(name)).hexdigest() != digest:
            errors.append(f"manifest: hash niezgodny dla {name}")
    for name in names:
        if name != spec["manifest"] and name not in listed:
            errors.append(f"plik spoza manifestu: {name}")
    return errors


def import_package(kind: str, data: bytes, store):
    """Weryfikuje manifest SHA-256, dopiero potem zapisuje projekt."""
    errors = verify_package(kind, data)
    if errors:
        raise ValueError("import odrzucony: " + "; ".join(errors))
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        raw = zf.read(KINDS[kind]["entry"]).decode("utf-8")
    validate_ir(raw)
    return store.save(kind, raw)
