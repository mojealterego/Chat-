#!/usr/bin/env python3
"""Kartridż .oxg i bramka wydania (punkt 7 planu MVP).

.oxg to jedna paczka ZIP w 100% offline (wizja OMEGA-GENESIS):
JSON IR gry, GDD, tekstowy eksport Godot (Tryb 0), provenance,
oznaczenie treści AI, raport bramki wydania i manifest z SHA-256
każdego pliku. Czysty Python stdlib, koszt 0 zł, bez kont.

Zawartość paczki:
  oxg-manifest.json   format, projekt, pliki + SHA-256, oznaczenie AI
  game.json           JSON IR (źródło prawdy gry)
  gdd.json            16-sekcyjne GDD
  provenance.json     pochodzenie treści i assetów AI
  AI-DISCLOSURE.txt   oznaczenie Play AI policy (PL/EN) + zgłaszanie
  release-gate.json   raport bramki wydania z chwili pakowania
  godot/...           eksport Godot 4 (project.godot, sceny, skrypty)

Bramka wydania (fail-closed, pakowanie odmawia przy błędach):
  walidator JSON IR + walidatory QD, Play AI policy (oznaczenie,
  zgłaszanie, provenance assetów AI), licencje assetów (brak/nieznana/
  copyleft blokują), filtr treści na tekstach gry, kompletność GDD
  i automatyczny playtest interpretera JSON IR do zakończenia.
Placeholdery ostrzegają, nie blokują (placeholder-first, 0 zł);
`strict_placeholders=True` zamienia je w błąd przed publikacją.

Pakowanie jest deterministyczne: stała data ZIP i sortowanie nazw,
więc ten sam projekt daje identyczny plik .oxg (ten sam SHA-256).

Użycie:
  python3 oxg.py pack projekt.json gra.oxg [--gdd gdd.json]
  python3 oxg.py verify gra.oxg
  python3 oxg.py unpack gra.oxg katalog
  python3 oxg.py gate projekt.json [--gdd gdd.json]
Kod wyjścia: 0 ok, 1 bramka/weryfikacja odrzuciła, 2 błąd wczytania.
"""
import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy
from gdd import generate_gdd, validate_gdd
from godot_export import export_project
from preview import PreviewError, PreviewSession
from validator import validate

OXG_VERSION = "1.0"
MANIFEST_NAME = "oxg-manifest.json"
REQUIRED_ENTRIES = (MANIFEST_NAME, "game.json", "gdd.json",
                    "provenance.json", "AI-DISCLOSURE.txt",
                    "release-gate.json", "godot/project.godot")
# Licencje assetów dopuszczone w paczce wydania. Copyleft i nieznane
# blokują: komponent niezgodny licencyjnie zastępujemy własną wersją
# (zasada projektu), nie wkładamy go do kartridża.
ALLOWED_LICENSES = {"own", "placeholder", "MIT", "Apache-2.0", "BSD-2-Clause",
                    "BSD-3-Clause", "CC0-1.0", "CC-BY-4.0", "licensed"}
_ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # deterministyczna paczka


class OxgError(Exception):
    """Bramka wydania albo weryfikacja paczki odrzuciła operację."""


# ---------------------------------------------------------------- playtest

def auto_playtest(doc, max_states=2000):
    """Bot skryptowy: przeszukuje interpreter JSON IR (DFS po stanach
    scena+zmienne, wybory widoczne, next, QTE sukces i porażka),
    aż osiągnie zakończenie. Zwraca dict z werdyktem i ścieżką kroków
    w formacie preview.play_script."""
    try:
        session = PreviewSession(doc)
    except (PreviewError, KeyError) as exc:
        return {"ok": False, "ending": None, "steps": [],
                "error": f"start playtestu: {exc}"}
    if session.finished:
        return {"ok": True, "ending": session.current["id"], "steps": []}
    seen = set()

    def state_key(snap):
        return (snap["scene"],
                json.dumps(snap["variables"], sort_keys=True, default=str))

    stack = [(session.snapshot(), [])]
    while stack and len(seen) < max_states:
        snap, steps = stack.pop()
        key = state_key(snap)
        if key in seen:
            continue
        seen.add(key)
        session.restore(snap)
        moves = [c["id"] for c in session.available_choices()]
        if session.has_qte():
            moves += ["qte:success", "qte:fail"]
        elif session.current.get("next"):
            moves.append("dalej")
        for move in reversed(moves):
            session.restore(snap)
            try:
                if move == "dalej":
                    session.advance()
                elif move.startswith("qte:"):
                    session.qte(move == "qte:success")
                else:
                    session.choose(move)
            except PreviewError:
                continue
            if session.finished:
                return {"ok": True, "ending": session.current["id"],
                        "steps": steps + [move]}
            stack.append((session.snapshot(), steps + [move]))
    return {"ok": False, "ending": None, "steps": [],
            "error": "playtest nie osiągnął żadnego zakończenia "
                     f"(sprawdzonych stanów: {len(seen)})"}


# ------------------------------------------------------------- bramka

def _texts(doc):
    yield doc.get("project", {}).get("title", "")
    for scene in doc.get("scenes", []):
        yield scene.get("title", "")
        yield scene.get("description", "")
        for choice in scene.get("choices", []):
            yield choice.get("label", "")


def release_gate(doc, gdd=None, disclosure_shown=True, report_enabled=True,
                 strict_placeholders=False):
    """Bramka wydania .oxg. Zwraca raport dict; ok=False blokuje pakowanie."""
    errors, warnings, checks = [], [], {}

    rep = validate(doc)  # JSON IR + QD (DAG, QTE, budżety, provenance)
    checks["json_ir_qd"] = {"ok": rep.ok, "errors": rep.errors,
                            "warnings": rep.warnings}
    errors += [f"JSON IR/QD: {e}" for e in rep.errors]
    warnings += rep.warnings

    pol = policy.check_project(doc, disclosure_shown, report_enabled)
    checks["play_ai_policy"] = pol
    errors += [f"Play AI policy: {e}" for e in pol["errors"]]
    warnings += pol["warnings"]

    blocked = [t for t in _texts(doc) if t and not policy.filter_text(t)["allowed"]]
    checks["content_filter"] = {"ok": not blocked, "blocked_texts": blocked}
    errors += [f"filtr treści odrzucił tekst gry: {t!r}" for t in blocked]

    lic_errors, placeholders = [], []
    for asset in doc.get("assets", []):
        lic = asset.get("license")
        if lic not in ALLOWED_LICENSES:
            lic_errors.append(
                f"asset {asset.get('id')!r}: licencja {lic!r} niedopuszczona "
                "w paczce (brak/nieznana/copyleft — zastąp własną wersją)")
        if asset.get("origin") == "placeholder":
            placeholders.append(asset.get("id"))
    checks["licenses"] = {"ok": not lic_errors, "errors": lic_errors}
    errors += lic_errors
    checks["placeholders"] = {"ok": not (strict_placeholders and placeholders),
                              "assets": placeholders}
    if placeholders:
        msg = f"placeholdery w paczce: {placeholders} (placeholder-first)"
        (errors if strict_placeholders else warnings).append(msg)

    if gdd is not None:
        g_errors, g_warnings = validate_gdd(gdd)
        checks["gdd"] = {"ok": not g_errors, "errors": g_errors,
                         "warnings": g_warnings}
        errors += [f"GDD: {e}" for e in g_errors]
        warnings += [f"GDD: {w}" for w in g_warnings]

    play = auto_playtest(doc) if rep.ok else {
        "ok": False, "ending": None, "steps": [],
        "error": "pominięty: JSON IR nie przeszedł walidatora"}
    checks["playtest"] = play
    if not play["ok"]:
        errors.append(f"playtest: {play.get('error', 'brak zakończenia')}")

    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "checks": checks}


# ------------------------------------------------------------- pakowanie

def _json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n").encode("utf-8")


def _disclosure_text(doc):
    uses_ai = policy.project_uses_ai(doc)
    lines = [
        "Oznaczenie treści AI / AI content disclosure",
        f"PL: {policy.AI_DISCLOSURE_PL}",
        f"EN: {policy.AI_DISCLOSURE_EN}",
        f"Zgłaszanie / Reporting: {policy.REPORT_LABEL_PL} / "
        f"{policy.REPORT_LABEL_EN}",
        f"Treści AI w tej paczce / AI content in this cartridge: "
        f"{'tak / yes' if uses_ai else 'nie / no'}",
        "Provenance assetów AI: provenance.json",
    ]
    return ("\n".join(lines) + "\n").encode("utf-8")


def pack_oxg(doc, out_path, gdd=None, disclosure_shown=True,
             report_enabled=True, strict_placeholders=False):
    """Pakuje projekt do .oxg po przejściu bramki wydania.

    Zwraca manifest dict. Przy odrzuceniu przez bramkę podnosi OxgError
    i nie zostawia pliku wyjściowego (fail-closed)."""
    project = doc.get("project", {})
    if gdd is None:
        gdd = generate_gdd(project.get("title", "Gra"),
                           archetype=project.get("archetype", "narrative")
                           if project.get("archetype") in
                           ("runner", "platformer2d", "puzzle", "narrative")
                           else "narrative",
                           style=project.get("style", ""),
                           tier=project.get("tier", "tier1_2d")
                           if project.get("tier") in
                           ("tier1_2d", "tier2_3d", "tier3_aa", "tier4_aaa")
                           else "tier1_2d",
                           project_id=project.get("id"))
    gate = release_gate(doc, gdd, disclosure_shown, report_enabled,
                        strict_placeholders)
    if not gate["ok"]:
        raise OxgError("bramka wydania odrzuciła paczkę: "
                       + "; ".join(gate["errors"]))

    files = {
        "game.json": _json_bytes(doc),
        "gdd.json": _json_bytes(gdd),
        "provenance.json": _json_bytes(doc.get("provenance", {})),
        "AI-DISCLOSURE.txt": _disclosure_text(doc),
        "release-gate.json": _json_bytes(gate),
    }
    with tempfile.TemporaryDirectory() as tmp:
        export_errors = export_project(doc, tmp)
        if export_errors:
            raise OxgError("eksport Godot odrzucony: "
                           + "; ".join(export_errors))
        for path in sorted(Path(tmp).rglob("*")):
            if path.is_file():
                files[f"godot/{path.relative_to(tmp).as_posix()}"] = \
                    path.read_bytes()

    manifest = {
        "oxg_version": OXG_VERSION,
        "format": "oxg-cartridge",
        "offline": True,
        "project": {"id": project.get("id"), "title": project.get("title"),
                    "archetype": project.get("archetype"),
                    "tier": project.get("tier")},
        "ir_version": doc.get("ir_version"),
        "start_scene": doc.get("start_scene"),
        "uses_ai": policy.project_uses_ai(doc),
        "ai_disclosure": {"pl": policy.AI_DISCLOSURE_PL,
                          "en": policy.AI_DISCLOSURE_EN,
                          "report_pl": policy.REPORT_LABEL_PL,
                          "report_en": policy.REPORT_LABEL_EN},
        "release_gate_ok": True,
        "playtest_ending": gate["checks"]["playtest"]["ending"],
        "files": {name: hashlib.sha256(data).hexdigest()
                  for name, data in sorted(files.items())},
    }
    files[MANIFEST_NAME] = _json_bytes(manifest)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    return manifest


# ------------------------------------------------- weryfikacja/rozpakowanie

def _unsafe_name(name):
    parts = Path(name).parts
    return name.startswith(("/", "\\")) or ".." in parts or ":" in parts[0]


def verify_oxg(path):
    """Weryfikuje integralność paczki. Zwraca listę błędów (pusta = ok)."""
    errors = []
    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        return [f"nie da się otworzyć paczki: {exc}"]
    with zf:
        names = zf.namelist()
        if len(names) != len(set(names)):
            errors.append("zdublowane wpisy w paczce")
        for name in names:
            if _unsafe_name(name):
                errors.append(f"niebezpieczna ścieżka w paczce: {name!r}")
        for required in REQUIRED_ENTRIES:
            if required not in names:
                errors.append(f"brak wymaganego pliku: {required}")
        if errors:
            return errors
        try:
            manifest = json.loads(zf.read(MANIFEST_NAME))
            doc = json.loads(zf.read("game.json"))
            gate = json.loads(zf.read("release-gate.json"))
        except (KeyError, json.JSONDecodeError) as exc:
            return [f"uszkodzony JSON w paczce: {exc}"]
        if not str(manifest.get("oxg_version", "")).startswith("1."):
            errors.append(f"nieobsługiwana wersja .oxg: "
                          f"{manifest.get('oxg_version')!r}")
        listed = manifest.get("files", {})
        for name, sha in listed.items():
            if name not in names:
                errors.append(f"manifest: brak pliku {name}")
            elif hashlib.sha256(zf.read(name)).hexdigest() != sha:
                errors.append(f"manifest: hash niezgodny dla {name}")
        for name in names:
            if name != MANIFEST_NAME and name not in listed:
                errors.append(f"plik spoza manifestu: {name}")
        rep = validate(doc)
        errors += [f"JSON IR/QD: {e}" for e in rep.errors]
        if not gate.get("ok"):
            errors.append("raport bramki wydania w paczce nie jest ok")
        if manifest.get("uses_ai") != policy.project_uses_ai(doc):
            errors.append("manifest: uses_ai niezgodne z projektem")
    return errors


def read_manifest(path):
    with zipfile.ZipFile(path) as zf:
        return json.loads(zf.read(MANIFEST_NAME))


def unpack_oxg(path, outdir):
    """Rozpakowuje paczkę po weryfikacji; zwraca manifest."""
    errors = verify_oxg(path)
    if errors:
        raise OxgError("weryfikacja paczki odrzuciła rozpakowanie: "
                       + "; ".join(errors))
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(name))
    return read_manifest(path)


# ------------------------------------------------------------------- CLI

def _load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_pack = sub.add_parser("pack", help="projekt JSON IR -> gra.oxg")
    p_pack.add_argument("project")
    p_pack.add_argument("out")
    p_pack.add_argument("--gdd")
    p_pack.add_argument("--strict-placeholders", action="store_true")
    p_gate = sub.add_parser("gate", help="sama bramka wydania")
    p_gate.add_argument("project")
    p_gate.add_argument("--gdd")
    p_gate.add_argument("--strict-placeholders", action="store_true")
    p_verify = sub.add_parser("verify", help="integralność paczki .oxg")
    p_verify.add_argument("package")
    p_unpack = sub.add_parser("unpack", help="rozpakuj paczkę .oxg")
    p_unpack.add_argument("package")
    p_unpack.add_argument("outdir")
    args = parser.parse_args(argv)
    try:
        if args.cmd in ("pack", "gate"):
            doc = _load_json(args.project)
            gdd = _load_json(args.gdd) if args.gdd else None
            if args.cmd == "gate":
                gate = release_gate(
                    doc, gdd,
                    strict_placeholders=args.strict_placeholders)
                print(json.dumps(gate, ensure_ascii=False, indent=2))
                return 0 if gate["ok"] else 1
            manifest = pack_oxg(
                doc, args.out, gdd,
                strict_placeholders=args.strict_placeholders)
            print(f"OK {args.out}: {len(manifest['files']) + 1} plików, "
                  f"playtest -> {manifest['playtest_ending']}")
            return 0
        if args.cmd == "verify":
            errors = verify_oxg(args.package)
            for e in errors:
                print(f"BŁĄD: {e}")
            print("WYNIK: " + ("OK" if not errors else "ODRZUCONA"))
            return 0 if not errors else 1
        manifest = unpack_oxg(args.package, args.outdir)
        print(f"OK rozpakowano {manifest['project']['title']!r} "
              f"do {args.outdir}")
        return 0
    except OxgError as exc:
        print(f"BŁĄD: {exc}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BŁĄD wczytania: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
