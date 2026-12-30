#!/usr/bin/env python3
"""Paczka offline aplikacji `.oxa` — odpowiednik kartridza `.oxg`
Game Buildera (wspolny wzorzec: deterministyczny ZIP, manifest SHA-256,
bramka wydania fail-closed).

Zawartosc: app.json (JSON IR), kotlin/ (eksport Kotlin/Compose),
provenance.json, AI-DISCLOSURE.txt (jesli tresc AI), release-gate.json,
oxa-manifest.json z SHA-256 kazdego pliku. Pakowanie deterministyczne
(stala data ZIP, sortowane nazwy). Weryfikacja: hashe, pliki spoza
manifestu, path traversal, wersja formatu.
Uzycie: python3 package.py pack <aplikacja.json> <plik.oxa>
        python3 package.py verify <plik.oxa>
"""
import hashlib
import io
import json
import sys
import zipfile

from export_kotlin import export
from validator import validate

FORMAT = "oxa/1.0"
ZIP_DATE = (2026, 12, 30, 0, 0, 0)


def release_gate(doc):
    """Bramka wydania fail-closed: lista bledow (pusta = mozna pakowac)."""
    errors = list(validate(doc).errors)
    for asset in doc.get("assets") or []:
        lic = (asset.get("license") or "").upper()
        if asset.get("origin") == "licensed" and any(
                x in lic for x in ("GPL", "AGPL", "LGPL", "BSL", "CC BY-NC")):
            errors.append(f"asset {asset.get('id')!r}: licencja {lic} niezgodna "
                          "z projektem — zastapic wlasna wersja")
    return errors


def pack(doc):
    """Zwraca bajty .oxa albo podnosi ValueError z bledami bramki."""
    errors = release_gate(doc)
    if errors:
        raise ValueError("bramka wydania odrzucila: " + "; ".join(errors))
    files = {"app.json": json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True)}
    for rel, content in export(doc).items():
        files[f"kotlin/{rel}"] = content
    files["provenance.json"] = json.dumps(
        doc.get("provenance") or {"ai_assets": []},
        ensure_ascii=False, indent=2, sort_keys=True)
    disclosure = (doc.get("ai_policy") or {}).get("disclosure")
    if disclosure:
        files["AI-DISCLOSURE.txt"] = (
            disclosure + "\nZglaszanie nieodpowiedniej tresci: w aplikacji.\n")
    files["release-gate.json"] = json.dumps(
        {"format": FORMAT, "gate": "passed", "errors": []},
        ensure_ascii=False, indent=2, sort_keys=True)
    manifest = {"format": FORMAT, "app": doc["app"]["id"],
                "files": {name: hashlib.sha256(content.encode()).hexdigest()
                          for name, content in sorted(files.items())}}
    files["oxa-manifest.json"] = json.dumps(manifest, ensure_ascii=False,
                                            indent=2, sort_keys=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, files[name])
    return buf.getvalue()


def verify(data):
    """Zwraca liste bledow integralnosci (pusta = OK)."""
    errors = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return ["nie jest poprawnym ZIP"]
    names = zf.namelist()
    for name in names:
        if name.startswith("/") or ".." in name.split("/"):
            errors.append(f"path traversal: {name}")
    if "oxa-manifest.json" not in names:
        return errors + ["brak oxa-manifest.json"]
    manifest = json.loads(zf.read("oxa-manifest.json"))
    if manifest.get("format") != FORMAT:
        errors.append(f"nieznany format: {manifest.get('format')!r}")
    listed = manifest.get("files") or {}
    for name, digest in listed.items():
        if name not in names:
            errors.append(f"brak pliku z manifestu: {name}")
        elif hashlib.sha256(zf.read(name)).hexdigest() != digest:
            errors.append(f"hash niezgodny: {name}")
    for name in names:
        if name != "oxa-manifest.json" and name not in listed:
            errors.append(f"plik spoza manifestu: {name}")
    if "app.json" in names:
        rep = validate(json.loads(zf.read("app.json")))
        errors += [f"app.json: {e}" for e in rep.errors]
    return errors


def main(argv):
    if len(argv) >= 4 and argv[1] == "pack":
        doc = json.loads(open(argv[2], encoding="utf-8").read())
        try:
            data = pack(doc)
        except ValueError as exc:
            print(f"ODRZUCONO: {exc}")
            return 1
        open(argv[3], "wb").write(data)
        print(f"OK: {argv[3]} ({len(data)} B)")
        return 0
    if len(argv) >= 3 and argv[1] == "verify":
        errors = verify(open(argv[2], "rb").read())
        for e in errors:
            print(f"BLAD: {e}")
        print("WYNIK: OK" if not errors else f"WYNIK: {len(errors)} bledow")
        return 0 if not errors else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
