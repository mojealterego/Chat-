#!/usr/bin/env python3
"""Audio lokalne Game Buildera (punkt 8 MVP, czysty stdlib, 0 zl).

Zakres wykonalny bez pobierania wag i bez kont:
- normalizacja tekstu PL pod TTS (liczby slownie, skroty, daty,
  godziny, jednostki, interpunkcja),
- kolejka dialogow z JSON IR (sceny dialogue/cutscene, opcjonalne
  pole `dialogue` w scenie, etykiety wyborow na zyczenie),
- kontrakt silnika TTS: mock generujacy WAV ciszy (placeholder-first,
  deterministyczny) oraz adaptery kontraktowe Piper/Kokoro/Chatterbox
  dzialajace wylacznie po intake licencji i z lokalna binarka/modellem
  wskazanymi przez uzytkownika (nic nie pobieramy),
- rejestr zgod glosowych: klonowanie i synteza glosu osoby tylko
  z wazna zgoda o odpowiednim zakresie (fail-closed); glosy
  syntetyczne (nie-osoba) zgody nie wymagaja, ale sa oznaczone.

Zasady licencji (INTAKE-LICENCJE.md): Piper deklarowane GPL-3.0 —
tylko proces zewnetrzny za zapora IPC, nigdy kod w aplikacji;
Kokoro Apache-2.0 i Chatterbox MIT deklarowane, do intake przed
uzyciem. Adapter odmawia syntezy, dopoki intake nie jest
zweryfikowane w konfiguracji.

Uzycie:
  python3 audio.py normalize "Spotkanie o 12:30, np. 3,5 km stad."
  python3 audio.py queue projekt.json [--choices]
  python3 audio.py synth projekt.json katalog_wyjsciowy [--consents zgody.json]
Kod wyjscia: 0 ok, 1 blad walidacji/zgody, 2 nie da sie wczytac.
"""
import hashlib
import json
import re
import struct
import subprocess
import sys
import wave
from datetime import date, datetime
from pathlib import Path

SAMPLE_RATE = 16000
CHARS_PER_SECOND = 15.0
MAX_CHUNK_CHARS = 180
DEFAULT_VOICE = "narrator-pl-synthetic"
SYNTHETIC_VOICES = {DEFAULT_VOICE, "postac-pl-synthetic"}


class AudioError(Exception):
    pass


# ---------------------------------------------------------------------------
# Normalizacja tekstu PL pod TTS
# ---------------------------------------------------------------------------

_ONES = ["zero", "jeden", "dwa", "trzy", "cztery", "pięć", "sześć",
         "siedem", "osiem", "dziewięć"]
_TEENS = ["dziesięć", "jedenaście", "dwanaście", "trzynaście",
          "czternaście", "piętnaście", "szesnaście", "siedemnaście",
          "osiemnaście", "dziewiętnaście"]
_TENS = {2: "dwadzieścia", 3: "trzydzieści", 4: "czterdzieści",
         5: "pięćdziesiąt", 6: "sześćdziesiąt", 7: "siedemdziesiąt",
         8: "osiemdziesiąt", 9: "dziewięćdziesiąt"}
_HUNDREDS = {1: "sto", 2: "dwieście", 3: "trzysta", 4: "czterysta",
             5: "pięćset", 6: "sześćset", 7: "siedemset",
             8: "osiemset", 9: "dziewięćset"}


def _below_1000(n):
    parts = []
    h, rest = divmod(n, 100)
    if h:
        parts.append(_HUNDREDS[h])
    if rest >= 20:
        t, o = divmod(rest, 10)
        parts.append(_TENS[t])
        if o:
            parts.append(_ONES[o])
    elif rest >= 10:
        parts.append(_TEENS[rest - 10])
    elif rest:
        parts.append(_ONES[rest])
    return " ".join(parts)


def _plural_form(n, one, few, many):
    if n == 1:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def number_to_words_pl(n):
    """Liczba calkowita 0 <= n < 10^9 slownie po polsku."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise AudioError(f"nie liczba calkowita: {n!r}")
    if n < 0:
        return "minus " + number_to_words_pl(-n)
    if n >= 10 ** 9:
        raise AudioError(f"liczba poza zakresem normalizacji: {n}")
    if n == 0:
        return _ONES[0]
    parts = []
    millions, rest = divmod(n, 10 ** 6)
    thousands, units = divmod(rest, 1000)
    if millions:
        if millions > 1:
            parts.append(_below_1000(millions))
        parts.append(_plural_form(millions, "milion", "miliony", "milionów"))
    if thousands:
        if thousands > 1:
            parts.append(_below_1000(thousands))
        parts.append(_plural_form(thousands, "tysiąc", "tysiące", "tysięcy"))
    if units:
        parts.append(_below_1000(units))
    return " ".join(parts)


_MONTHS_GEN = ["stycznia", "lutego", "marca", "kwietnia", "maja",
               "czerwca", "lipca", "sierpnia", "września",
               "października", "listopada", "grudnia"]

_ABBREVIATIONS = [
    (r"m\.in\.", "między innymi"),
    (r"np\.", "na przykład"),
    (r"itd\.", "i tak dalej"),
    (r"itp\.", "i tym podobne"),
    (r"tzn\.", "to znaczy"),
    (r"tzw\.", "tak zwany"),
    (r"prof\.", "profesor"),
    (r"dr\.?", "doktor"),
    (r"ul\.", "ulica"),
    (r"al\.", "aleja"),
    (r"pl\.", "plac"),
    (r"godz\.", "godzina"),
    (r"sek\.", "sekund"),
    (r"ok\.", "około"),
    (r"nr\.?", "numer"),
    (r"str\.", "strona"),
    (r"rys\.", "rysunek"),
    (r"wg\.?", "według"),
    (r"im\.", "imienia"),
    (r"św\.", "świętego"),
]

_UNITS_AFTER_NUMBER = [
    (r"zł\.?", "złotych"),
    (r"gr\.?", "groszy"),
    (r"%", "procent"),
    (r"°C", "stopni Celsjusza"),
    (r"km\.?", "kilometrów"),
    (r"cm\.?", "centymetrów"),
    (r"mm\.?", "milimetrów"),
    (r"kg\.?", "kilogramów"),
    (r"MB", "megabajtów"),
    (r"GB", "gigabajtów"),
]


def _decimal_words(int_part, frac_part):
    words = number_to_words_pl(int(int_part)) + " przecinek"
    for digit in frac_part:
        words += " " + _ONES[int(digit)]
    return words


def normalize_pl(text):
    """Tekst PL -> forma do przeczytania przez TTS.

    Liczby, daty ISO, godziny, skroty, jednostki po liczbie,
    interpunkcja pauzowa. Oryginal zostaje w kolejce dialogow;
    normalizacja nie zmienia znaczenia, tylko zapis.
    """
    if not isinstance(text, str):
        raise AudioError("tekst do normalizacji musi byc stringiem")
    s = text.strip()
    # Daty ISO: 2026-12-30 -> trzydziesci grudnia dwa tysiace...
    def _date(m):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        return (f"{number_to_words_pl(d)} {_MONTHS_GEN[mo - 1]} "
                f"{number_to_words_pl(y)}")
    s = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", _date, s)
    # Godziny: 12:30 -> dwanascie trzydziesci; 12:05 -> dwanascie zero piec
    def _time(m):
        h, mi = int(m.group(1)), int(m.group(2))
        if h > 23 or mi > 59:
            return m.group(0)
        minute = number_to_words_pl(mi) if mi >= 10 else (
            "zero " + number_to_words_pl(mi) if mi else "zero zero")
        return f"{number_to_words_pl(h)} {minute}"
    s = re.sub(r"\b(\d{1,2}):(\d{2})\b", _time, s)
    # Separatory tysiecy: 1 000 / 1.000 (kropka tylko przed 3 cyframi)
    s = re.sub(r"\b(\d{1,3})(?:[ .](\d{3}))+\b",
               lambda m: m.group(0).replace(" ", "").replace(".", ""), s)
    # Skroty (przed liczbami, zeby kropki skrotow nie mylily parsera)
    for pattern, expansion in _ABBREVIATIONS:
        s = re.sub(rf"(?i)(?<![\w]){pattern}(?![\w])", expansion, s)
    # Jednostki po liczbie: 5 zl -> piec zlotych (liczbe zamieniamy nizej)
    for pattern, expansion in _UNITS_AFTER_NUMBER:
        s = re.sub(rf"(\d)\s*{pattern}(?![\w])", rf"\1 {expansion}", s)
    s = re.sub(r"(?<![\w])zł\.?(?![\w])", "złotych", s)
    # Liczby dziesietne z przecinkiem lub kropka: 3,5 / 3.5
    s = re.sub(r"\b(\d+)[.,](\d+)\b",
               lambda m: _decimal_words(m.group(1), m.group(2)), s)
    # Liczby calkowite (z opcjonalnym minusem)
    def _int(m):
        return number_to_words_pl(int(m.group(0).replace("−", "-")))
    s = re.sub(r"(?<![\w])[-−]?\d+(?![\w])", _int, s)
    # Interpunkcja pauzowa i znaki nieczytelne dla TTS
    s = s.replace("…", ".").replace("...", ".")
    s = re.sub(r"\s*[—–]\s*", ", ", s)
    s = re.sub(r"[„”\"«»‚‘’']", "", s)
    s = re.sub(r"\s*&\s*", " i ", s)
    s = re.sub(r"\s*\+\s*", " plus ", s)
    s = re.sub(r"\s*=\s*", " równa się ", s)
    s = re.sub(r"[#*_`~^|\\/<>{}\[\]]", " ", s)
    s = re.sub(r"\(([^)]*)\)", r", \1,", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"([,;:])\s*([.!?])", r"\2", s)
    s = re.sub(r"([.!?]){2,}", r"\1", s)
    s = re.sub(r",\s*,", ",", s)
    return s.strip(" ,")


def split_chunks(text, max_chars=MAX_CHUNK_CHARS):
    """Dzieli znormalizowany tekst na fragmenty <= max_chars pod TTS."""
    sentences = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    chunks, current = [], ""
    for sentence in sentences:
        pieces = [sentence]
        while len(pieces[-1]) > max_chars:
            cut = pieces[-1].rfind(", ", 0, max_chars)
            if cut < max_chars // 3:
                cut = pieces[-1].rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            pieces[-1], tail = pieces[-1][:cut].strip(), pieces[-1][cut:].strip(" ,")
            pieces.append(tail)
        for piece in pieces:
            if current and len(current) + 1 + len(piece) > max_chars:
                chunks.append(current)
                current = piece
            else:
                current = f"{current} {piece}".strip()
    if current:
        chunks.append(current)
    return chunks


def estimate_seconds(text):
    return round(max(0.4, len(text) / CHARS_PER_SECOND), 2)


# ---------------------------------------------------------------------------
# Kolejka dialogow z JSON IR
# ---------------------------------------------------------------------------

def _voice_for(doc, speaker, explicit=None):
    if explicit:
        return explicit
    for voice in doc.get("voices", []):
        if isinstance(voice, dict) and voice.get("speaker") == speaker:
            return voice["id"]
    return DEFAULT_VOICE


def dialogue_queue(doc, include_choices=False):
    """Kolejka kwestii do syntezy z projektu JSON IR.

    Zrodlo kwestii: pole `dialogue` sceny (lista {speaker, text,
    voice_id?}); bez niego opis scen dialogue/cutscene/ending jako
    kwestia narratora. Etykiety wyborow tylko na zyczenie
    (include_choices) — domyslnie nie czytamy UI graczowi.
    """
    if not isinstance(doc, dict) or not isinstance(doc.get("scenes"), list):
        raise AudioError("dokument JSON IR bez listy scenes")
    queue = []
    for scene in doc["scenes"]:
        if not isinstance(scene, dict):
            continue
        sid = scene.get("id", "?")
        lines = scene.get("dialogue")
        if isinstance(lines, list) and lines:
            items = [(ln.get("speaker", "narrator"), ln.get("text", ""),
                      ln.get("voice_id")) for ln in lines if isinstance(ln, dict)]
        elif scene.get("kind") in ("dialogue", "cutscene", "ending") \
                and scene.get("description"):
            items = [("narrator", scene["description"], None)]
        else:
            items = []
        if include_choices:
            items += [("narrator", c.get("label", ""), None)
                      for c in scene.get("choices", []) if isinstance(c, dict)]
        for index, (speaker, raw, voice_id) in enumerate(items):
            if not raw or not str(raw).strip():
                continue
            normalized = normalize_pl(str(raw))
            voice = _voice_for(doc, speaker, voice_id)
            digest = hashlib.sha256(
                f"{voice}\n{normalized}".encode("utf-8")).hexdigest()
            queue.append({
                "id": f"{sid}:{index}",
                "scene": sid,
                "speaker": speaker,
                "voice_id": voice,
                "text": str(raw),
                "normalized": normalized,
                "chunks": split_chunks(normalized),
                "est_seconds": estimate_seconds(normalized),
                "text_sha256": digest,
            })
    return queue


# ---------------------------------------------------------------------------
# Rejestr zgod glosowych (fail-closed)
# ---------------------------------------------------------------------------

CONSENT_SCOPES = {"synthesis", "cloning", "commercial"}


def _parse_day(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value)).date()


def validate_consent(registry, voice_id, purpose="synthesis",
                     doc=None, today=None):
    """(ok, powod). Glos syntetyczny: ok bez zgody, oznaczony.
    Glos osoby (klonowany/nagrany): wymaga waznej zgody w rejestrze
    z zakresem obejmujacym cel; brak wpisu = odmowa."""
    if purpose not in CONSENT_SCOPES:
        return False, f"nieznany cel uzycia glosu: {purpose}"
    declared = {}
    if isinstance(doc, dict):
        declared = {v["id"]: v for v in doc.get("voices", [])
                    if isinstance(v, dict) and v.get("id")}
    voice = declared.get(voice_id)
    if voice_id in SYNTHETIC_VOICES or (voice and voice.get("kind") == "synthetic"):
        return True, "glos syntetyczny (nie-osoba), zgoda nie wymagana"
    entries = []
    if isinstance(registry, dict):
        entries = registry.get("consents", [])
    elif isinstance(registry, list):
        entries = registry
    today = today or date.today()
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("voice_id") != voice_id:
            continue
        if entry.get("revoked"):
            return False, f"zgoda dla glosu {voice_id} cofnieta"
        scopes = set(entry.get("scopes", []))
        if purpose not in scopes:
            return False, (f"zgoda dla glosu {voice_id} nie obejmuje "
                           f"zakresu {purpose} (ma: {sorted(scopes)})")
        if not entry.get("proof_ref"):
            return False, f"zgoda dla glosu {voice_id} bez proof_ref"
        try:
            if entry.get("granted_at") and _parse_day(entry["granted_at"]) > today:
                return False, f"zgoda dla glosu {voice_id} jeszcze nie obowiazuje"
            if entry.get("expires_at") and _parse_day(entry["expires_at"]) < today:
                return False, f"zgoda dla glosu {voice_id} wygasla"
        except ValueError:
            return False, f"zgoda dla glosu {voice_id}: zla data"
        return True, f"zgoda wazna ({entry.get('proof_ref')})"
    return False, f"brak zgody w rejestrze dla glosu {voice_id} (fail-closed)"


# ---------------------------------------------------------------------------
# Silniki TTS: mock WAV + adaptery kontraktowe po intake
# ---------------------------------------------------------------------------

class MockTtsEngine:
    """Placeholder-first: deterministyczny WAV ciszy o dlugosci
    szacowanej z tekstu. Pozwala budowac i testowac caly potok
    audio przy 0 zl, zanim wejdzie prawdziwy TTS po intake."""
    name = "mock-silence"
    declared_license = "own"
    placeholder = True

    def synthesize(self, text, voice_id, out_path):
        seconds = estimate_seconds(text)
        frames = int(seconds * SAMPLE_RATE)
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(out_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(struct.pack("<%dh" % frames, *([0] * frames)))
        return {"engine": self.name, "voice_id": voice_id,
                "seconds": seconds, "placeholder": True,
                "sample_rate": SAMPLE_RATE}


class ExternalTtsAdapter:
    """Kontrakt adaptera zewnetrznego TTS. Synteza tylko, gdy:
    intake licencji zweryfikowane (intake_verified=True w konfiguracji
    po wpisie w intake/), binarka i model istnieja lokalnie.
    Nic nie pobieramy; wagi dostarcza uzytkownik."""
    name = "external"
    declared_license = "do intake"
    placeholder = False
    external_process_only = False

    def __init__(self, binary=None, model_path=None, intake_verified=False):
        self.binary = binary
        self.model_path = model_path
        self.intake_verified = intake_verified

    def command(self, out_path):
        raise AudioError(f"adapter {self.name}: brak szablonu komendy "
                         "(kontrakt do uzupelnienia po intake)")

    def synthesize(self, text, voice_id, out_path):
        if not self.intake_verified:
            raise AudioError(
                f"adapter {self.name} ({self.declared_license}): intake "
                "licencji niezweryfikowane — synteza zablokowana")
        if not self.binary or not Path(self.binary).exists():
            raise AudioError(f"adapter {self.name}: brak lokalnej binarki")
        if not self.model_path or not Path(self.model_path).exists():
            raise AudioError(f"adapter {self.name}: brak lokalnego modelu")
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(self.command(out_path), input=text,
                              capture_output=True, text=True, timeout=300)
        if proc.returncode != 0 or not out_path.exists():
            raise AudioError(f"adapter {self.name}: synteza nieudana "
                             f"(kod {proc.returncode})")
        return {"engine": self.name, "voice_id": voice_id,
                "placeholder": False}


class PiperAdapter(ExternalTtsAdapter):
    # Piper deklarowane GPL-3.0: wylacznie proces zewnetrzny (IPC),
    # kod nigdy nie wchodzi do aplikacji; glosy maja wlasne licencje.
    name = "piper"
    declared_license = "GPL-3.0 (deklarowane, do intake)"
    external_process_only = True

    def command(self, out_path):
        return [self.binary, "-m", self.model_path, "-f", str(out_path)]


class KokoroAdapter(ExternalTtsAdapter):
    name = "kokoro"
    declared_license = "Apache-2.0 (deklarowane, do intake)"


class ChatterboxAdapter(ExternalTtsAdapter):
    name = "chatterbox"
    declared_license = "MIT (deklarowane, do intake)"


ADAPTERS = {cls.name: cls for cls in
            (PiperAdapter, KokoroAdapter, ChatterboxAdapter)}


def synthesize_queue(doc, out_dir, engine=None, registry=None,
                     include_choices=False, purpose="synthesis"):
    """Synteza calej kolejki; zgody sprawdzane PRZED pierwsza synteza
    (fail-closed: jedna kwestia bez zgody blokuje cala paczke).
    Zwraca manifest z hashami plikow i provenance kazdej kwestii."""
    engine = engine or MockTtsEngine()
    queue = dialogue_queue(doc, include_choices=include_choices)
    for item in queue:
        ok, reason = validate_consent(registry, item["voice_id"],
                                      purpose=purpose, doc=doc)
        if not ok:
            raise AudioError(f"kwestia {item['id']}: {reason}")
        item["consent"] = reason
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_items = []
    for item in queue:
        filename = f"{item['text_sha256'][:16]}.wav"
        path = out_dir / filename
        cached = path.exists()
        meta = {"engine": engine.name, "placeholder": engine.placeholder}
        if not cached:
            meta = engine.synthesize(item["normalized"], item["voice_id"], path)
        manifest_items.append({
            "id": item["id"], "scene": item["scene"],
            "speaker": item["speaker"], "voice_id": item["voice_id"],
            "file": filename, "cached": cached,
            "text_sha256": item["text_sha256"],
            "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "est_seconds": item["est_seconds"],
            "engine": meta.get("engine", engine.name),
            "placeholder": bool(meta.get("placeholder", engine.placeholder)),
            "consent": item["consent"],
            "ai_generated": not engine.placeholder,
        })
    manifest = {
        "format": "gamebuilder-audio-manifest/1",
        "project": (doc.get("project") or {}).get("id"),
        "engine": engine.name,
        "placeholder": engine.placeholder,
        "items": manifest_items,
        "total_est_seconds": round(
            sum(i["est_seconds"] for i in manifest_items), 2),
    }
    (out_dir / "audio-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n", encoding="utf-8")
    return manifest


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "normalize":
            print(normalize_pl(" ".join(rest)))
            return 0
        if cmd in ("queue", "synth"):
            if not rest:
                print("podaj plik projektu JSON IR", file=sys.stderr)
                return 2
            doc = json.loads(Path(rest[0]).read_text(encoding="utf-8"))
            if cmd == "queue":
                print(json.dumps(
                    dialogue_queue(doc, include_choices="--choices" in rest),
                    ensure_ascii=False, indent=2))
                return 0
            if len(rest) < 2:
                print("podaj katalog wyjsciowy", file=sys.stderr)
                return 2
            registry = None
            if "--consents" in rest:
                registry = json.loads(Path(
                    rest[rest.index("--consents") + 1]).read_text(
                        encoding="utf-8"))
            manifest = synthesize_queue(doc, rest[1], registry=registry,
                                        include_choices="--choices" in rest)
            print(f"OK: {len(manifest['items'])} kwestii, "
                  f"~{manifest['total_est_seconds']} s, "
                  f"silnik {manifest['engine']}"
                  f"{' (placeholder)' if manifest['placeholder'] else ''}")
            return 0
        print(f"nieznana komenda: {cmd}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BLAD WCZYTANIA: {exc}", file=sys.stderr)
        return 2
    except AudioError as exc:
        print(f"BLAD: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
