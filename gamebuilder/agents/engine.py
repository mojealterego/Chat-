"""Interfejs silnika LLM + mock deterministyczny + adapter llama.cpp.

Petla agentow (loop.py) rozmawia tylko z interfejsem LlmEngine, wiec
ten sam kod dziala na mocku (testy, koszt 0 zl, bez wag) i na
prawdziwym modelu lokalnym. Adapter llama.cpp jest kontraktowy:
wywoluje zewnetrzna binarke llama-cli (MIT, osobny intake) z modelem
GGUF zweryfikowanym przez model.verify_gguf i gramatyka GBNF;
zaden kod llama.cpp nie jest kopiowany do repo.
"""
import copy
import json
import re
import subprocess
from dataclasses import dataclass, field

from .grammar import JSON_IR_GRAMMAR
from .model import verify_gguf


@dataclass
class GenerationRequest:
    role_id: str
    system_prompt: str
    user_prompt: str
    brief: str = ""
    doc: dict = None            # dokument wejsciowy (None = tworzenie)
    errors: list = field(default_factory=list)  # bledy walidatora do poprawki
    max_tokens: int = 2048
    temperature: float = 0.2


@dataclass
class GenerationResult:
    text: str
    engine: str
    prompt_tokens: int = 0
    output_tokens: int = 0


class LlmEngine:
    name = "abstract"

    def generate(self, request):
        raise NotImplementedError


def _slug(text, fallback="nowa-gra"):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:40] or fallback


def _skeleton(brief):
    title = (brief.strip().split(".")[0][:60] or "Nowa gra")
    return {
        "ir_version": "1.0",
        "project": {"id": _slug(title), "title": title,
                    "tier": "tier1_2d", "archetype": "platformer",
                    "language": "pl"},
        "start_scene": "menu",
        "scenes": [
            {"id": "menu", "kind": "menu", "title": "Menu glowne",
             "choices": [{"id": "graj", "label": "Graj",
                          "target": "poziom1"}]},
            {"id": "poziom1", "kind": "level", "title": "Poziom 1",
             "description": brief.strip()[:200],
             "assets": ["bohater"],
             "choices": [
                 {"id": "dalej", "label": "Idz dalej", "target": "finale"},
                 {"id": "wroc", "label": "Wroc do menu", "target": "menu"}]},
            {"id": "finale", "kind": "ending", "title": "Zakonczenie"},
        ],
        "variables": [{"id": "punkty", "type": "int", "initial": 0}],
        "logic_nodes": [],
        "assets": [{"id": "bohater", "kind": "sprite",
                    "origin": "placeholder", "license": "own"}],
        "provenance": {"created_by": "gamebuilder-agents-mock",
                       "ai_assets": []},
    }


def _repair(doc, errors):
    """Deterministyczne naprawy znanych klas bledow walidatora."""
    doc = copy.deepcopy(doc)
    scenes = doc.setdefault("scenes", [])
    ids = [s.get("id") for s in scenes if isinstance(s, dict)]
    # duplikaty id: zostaw pierwsze wystapienie
    seen, unique = set(), []
    for scene in scenes:
        if scene.get("id") in seen:
            continue
        seen.add(scene.get("id"))
        unique.append(scene)
    scenes[:] = unique
    ids = [s["id"] for s in scenes]
    if not any(s.get("kind") == "ending" for s in scenes):
        scenes.append({"id": "finale", "kind": "ending",
                       "title": "Zakonczenie"})
        ids.append("finale")
    ending = next(s["id"] for s in scenes if s.get("kind") == "ending")
    if doc.get("start_scene") not in ids:
        doc["start_scene"] = ids[0]
    for scene in scenes:
        if scene.get("next") and scene["next"] not in ids:
            scene["next"] = ending
        for choice in scene.get("choices", []):
            if choice.get("target") not in ids:
                choice["target"] = ending
        has_exit = bool(scene.get("next") or scene.get("choices")
                        or scene.get("fail_forward"))
        if scene.get("kind") != "ending" and not has_exit:
            scene["next"] = ending
    ai_ids = {e.get("asset_id")
              for e in doc.get("provenance", {}).get("ai_assets", [])}
    for asset in doc.get("assets", []):
        if asset.get("origin") == "generated_ai" and asset["id"] not in ai_ids:
            doc.setdefault("provenance", {}).setdefault("ai_assets", [])
            doc["provenance"]["ai_assets"].append(
                {"asset_id": asset["id"], "tool": "local-llm",
                 "license": asset.get("license", "unknown")})
    return doc


class MockLlmEngine(LlmEngine):
    """Deterministyczny zamiennik modelu do testow i trybu offline.

    Bez wag, bez sieci, koszt 0 zl. Zachowanie wg roli:
    director tworzy szkielet z briefu, mechanics doklada wezly logiki,
    narrative doklada scene dialogu, qa naprawia bledy walidatora.
    Opcjonalna kolejka `scripted` pozwala testom zasymulowac bledne
    wyjscia modelu (np. tekst zamiast JSON) i sprawdzic petle poprawek.
    """
    name = "mock-deterministic"

    def __init__(self, scripted=None):
        self.scripted = list(scripted or [])
        self.calls = []

    def generate(self, request):
        self.calls.append(request)
        if self.scripted:
            text = self.scripted.pop(0)
            return GenerationResult(text, self.name)
        if request.errors and request.doc is not None:
            doc = _repair(request.doc, request.errors)
        elif request.role_id == "director" or request.doc is None:
            doc = _skeleton(request.brief or request.user_prompt)
        elif request.role_id == "mechanics":
            doc = copy.deepcopy(request.doc)
            have = {n["id"] for n in doc.get("logic_nodes", [])}
            for node in (
                    {"id": "fizyka-ruchu", "kind": "physics",
                     "params": {"gravity": 980, "jump_velocity": 420}},
                    {"id": "ekonomia-punktow", "kind": "economy",
                     "params": {"coin_value": 1, "revive_cost": 10}}):
                if node["id"] not in have:
                    doc.setdefault("logic_nodes", []).append(node)
            for scene in doc["scenes"]:
                if scene.get("kind") == "level":
                    logic = scene.setdefault("logic", [])
                    for nid in ("fizyka-ruchu", "ekonomia-punktow"):
                        if nid not in logic:
                            logic.append(nid)
        elif request.role_id == "narrative":
            doc = copy.deepcopy(request.doc)
            ids = {s["id"] for s in doc["scenes"]}
            if "rozmowa" not in ids:
                ending = next((s["id"] for s in doc["scenes"]
                               if s.get("kind") == "ending"), None)
                level = next((s for s in doc["scenes"]
                              if s.get("kind") == "level"), None)
                if level is not None and ending:
                    doc["scenes"].append({
                        "id": "rozmowa", "kind": "dialogue",
                        "title": "Rozmowa",
                        "description": request.brief[:200],
                        "choices": [
                            {"id": "zgoda", "label": "Zgadzam sie",
                             "target": ending},
                            {"id": "odmowa", "label": "Odmawiam",
                             "target": level["id"]}],
                        "fail_forward": ending})
                    level.setdefault("choices", []).append(
                        {"id": "porozmawiaj", "label": "Porozmawiaj",
                         "target": "rozmowa"})
        else:  # qa bez bledow: dokument bez zmian
            doc = copy.deepcopy(request.doc)
        return GenerationResult(json.dumps(doc, ensure_ascii=False),
                                self.name)


class LlamaCppEngine(LlmEngine):
    """Adapter kontraktowy do lokalnego llama.cpp (GGUF, mmap).

    Wymaga: binarki llama-cli zainstalowanej przez uzytkownika
    (licencja MIT, intake w rejestrze komponentow) i pliku modelu
    przechodzacego verify_gguf. Gramatyka GBNF ogranicza wyjscie do
    skladni JSON; semantyke sprawdza walidator w petli. Bez binarki
    lub przy niezgodnym SHA-256 silnik odmawia pracy (fail-closed),
    zamiast pobierac cokolwiek z sieci.
    """
    name = "llama.cpp-local"

    def __init__(self, model_spec, llama_cli="llama-cli", timeout_s=300):
        self.spec = model_spec
        self.llama_cli = llama_cli
        self.timeout_s = timeout_s

    def generate(self, request):
        check = verify_gguf(self.spec)
        if not check.ok:
            raise RuntimeError("model odrzucony: " + "; ".join(check.errors))
        prompt = request.system_prompt + "\n\n" + request.user_prompt
        cmd = [self.llama_cli, "-m", self.spec.path,
               "-c", str(self.spec.context_tokens),
               "-n", str(request.max_tokens),
               "--temp", str(request.temperature),
               "--grammar", JSON_IR_GRAMMAR,
               "--no-display-prompt", "-p", prompt]
        if self.spec.mmap:
            cmd.append("--mmap")
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=self.timeout_s)
        except FileNotFoundError as exc:
            raise RuntimeError(
                f"brak binarki {self.llama_cli}: zainstaluj llama.cpp "
                "(MIT) albo uzyj mocka") from exc
        if proc.returncode != 0:
            raise RuntimeError(f"llama-cli blad {proc.returncode}: "
                               f"{proc.stderr.strip()[:400]}")
        return GenerationResult(proc.stdout.strip(), self.name)
