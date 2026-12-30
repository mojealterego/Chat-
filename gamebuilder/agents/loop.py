"""Petla agentow: prompt -> model -> walidator -> poprawka.

Zasada bezpieczenstwa: dokument trafia dalej (edytor, eksporter)
tylko, gdy przejdzie walidator JSON IR z punktu 1. Bledne wyjscie
modelu (nie-JSON, slepa uliczka, softlock, brak provenance) wraca
do modelu jako lista bledow; po wyczerpaniu prob petla zwraca
porazke z historia, zamiast przepuszczac wadliwy dokument.
"""
import json
import pathlib
import sys
from dataclasses import dataclass, field

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from validator import validate  # noqa: E402

from .engine import GenerationRequest  # noqa: E402
from .grammar import OUTPUT_RULES_PL, extract_json_ir, OutputError  # noqa: E402
from .roles import PIPELINE, ROLES  # noqa: E402


@dataclass
class Attempt:
    role_id: str
    number: int
    errors: list
    warnings: list = field(default_factory=list)


@dataclass
class LoopResult:
    ok: bool
    doc: dict = None
    attempts: list = field(default_factory=list)
    engine: str = ""


def _user_prompt(role, brief, doc, errors):
    parts = [f"Rola: {role.name_pl}. Cel: {role.goal}",
             f"Kontrakt wyjscia: {role.output_contract}.",
             OUTPUT_RULES_PL,
             f"Brief: {brief}"]
    if doc is not None:
        parts.append("Dokument wejsciowy JSON IR:\n"
                     + json.dumps(doc, ensure_ascii=False))
    if errors:
        parts.append("Poprzednie wyjscie odrzucil walidator. Bledy:\n- "
                     + "\n- ".join(errors)
                     + "\nPopraw dokument i zwroc calosc.")
    return "\n\n".join(parts)


class AgentLoop:
    def __init__(self, engine, max_attempts=3):
        self.engine = engine
        self.max_attempts = max_attempts

    def run_role(self, role_id, brief, doc=None):
        role = ROLES[role_id]
        attempts = []
        errors = []
        current = doc
        for number in range(1, self.max_attempts + 1):
            request = GenerationRequest(
                role_id=role_id,
                system_prompt=role.system_prompt,
                user_prompt=_user_prompt(role, brief, current, errors),
                brief=brief, doc=current, errors=errors)
            result = self.engine.generate(request)
            try:
                candidate = extract_json_ir(result.text)
            except OutputError as exc:
                errors = [str(exc)]
                attempts.append(Attempt(role_id, number, errors))
                continue
            report = validate(candidate)
            attempts.append(Attempt(role_id, number, list(report.errors),
                                    list(report.warnings)))
            if report.ok:
                return LoopResult(True, candidate, attempts, result.engine)
            errors = list(report.errors)
            current = candidate
        return LoopResult(False, None, attempts, self.engine.name)

    def run_pipeline(self, brief, roles=PIPELINE):
        """director -> mechanics -> narrative -> qa, jeden dokument."""
        doc = None
        all_attempts = []
        for role_id in roles:
            result = self.run_role(role_id, brief, doc)
            all_attempts.extend(result.attempts)
            if not result.ok:
                return LoopResult(False, None, all_attempts, result.engine)
            doc = result.doc
        return LoopResult(True, doc, all_attempts, self.engine.name)
