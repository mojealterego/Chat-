"""Demo offline: brief -> potok rol na mocku -> JSON IR.

Uzycie: python3 -m gamebuilder.agents "platformowka o latarni"
(z katalogu glownego repo; bez modelu i sieci, koszt 0 zl).
"""
import json
import sys

from .engine import MockLlmEngine
from .loop import AgentLoop


def main(argv):
    brief = " ".join(argv[1:]) or "Mala platformowka 2D o latarni morskiej"
    result = AgentLoop(MockLlmEngine()).run_pipeline(brief)
    for attempt in result.attempts:
        status = "OK" if not attempt.errors else "; ".join(attempt.errors)
        print(f"[{attempt.role_id} proba {attempt.number}] {status}",
              file=sys.stderr)
    if not result.ok:
        print("Petla nie dala poprawnego dokumentu.", file=sys.stderr)
        return 1
    print(json.dumps(result.doc, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
