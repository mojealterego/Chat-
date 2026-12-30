"""Pamiec dlugoterminowa czatu: fakty tylko za zgoda uzytkownika.

Zasady (fail-closed):
- Fakt trafia do pamieci trwalej tylko po jawnej zgodzie
  (``consent=True`` przy dodaniu albo zatwierdzenie propozycji).
  Propozycje modelu czekaja w kolejce ``pending`` i nie sa
  wstrzykiwane do kontekstu przed zatwierdzeniem.
- Przeglad, edycja i usuwanie sa zawsze dostepne; usuniecie
  wymaga potwierdzenia ``USUN`` (jak kategorie danych).
- Sekrety (klucze, hasla, tokeny) sa odrzucane — sejf Keystore
  jest jedynym miejscem na sekrety.
- Wstrzykiwanie do kontekstu: wybor faktow wg trafnosci do
  zapytania (przypiete najpierw), twardy limit tokenow
  (szacunek: ~4 znaki/token), raport co pominieto.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field

MAX_FACTS = 500
MAX_FACT_CHARS = 500
DEFAULT_TOKEN_BUDGET = 512
_SECRET_RE = re.compile(
    r"(api[_-]?key|haslo|password|token|secret|klucz\s*api|bearer)\s*[:=]",
    re.IGNORECASE)


def estimate_tokens(text: str) -> int:
    """Szacunek tokenow: ~4 znaki na token, min. 1 dla niepustego."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def _tokens(text: str) -> set[str]:
    plain = unicodedata.normalize(
        "NFKD", text.replace("ł", "l").replace("Ł", "L"))
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", plain.lower()))


@dataclass
class Fact:
    id: str
    text: str
    source: str = "user"          # user | model (propozycja)
    pinned: bool = False
    created: int = 0              # licznik logiczny, nie czas zegara

    def as_dict(self) -> dict:
        return {"id": self.id, "text": self.text, "source": self.source,
                "pinned": self.pinned, "created": self.created}


@dataclass
class LongTermMemory:
    facts: dict[str, Fact] = field(default_factory=dict)
    pending: dict[str, Fact] = field(default_factory=dict)
    _seq: int = 0

    # -- walidacja -------------------------------------------------
    @staticmethod
    def _validate(text: str) -> str:
        clean = " ".join((text or "").split())
        if not clean:
            raise ValueError("pusty fakt")
        if len(clean) > MAX_FACT_CHARS:
            raise ValueError("fakt za dlugi")
        if _SECRET_RE.search(clean):
            raise ValueError("sekret nie trafia do pamieci")
        return clean

    def _new_id(self, text: str) -> str:
        self._seq += 1
        digest = hashlib.sha256(
            f"{self._seq}:{text}".encode()).hexdigest()[:10]
        return f"fakt-{digest}"

    # -- dodawanie za zgoda ----------------------------------------
    def add(self, text: str, consent: bool = False,
            pinned: bool = False) -> Fact:
        """Dodanie bezposrednie wymaga jawnej zgody uzytkownika."""
        if not consent:
            raise PermissionError(
                "fakt wymaga zgody uzytkownika (consent=True)")
        clean = self._validate(text)
        if len(self.facts) >= MAX_FACTS:
            raise ValueError("limit faktow pamieci")
        fact = Fact(self._new_id(clean), clean, "user", pinned,
                    self._seq)
        self.facts[fact.id] = fact
        return fact

    def propose(self, text: str) -> Fact:
        """Propozycja modelu: kolejka oczekujacych, poza kontekstem."""
        clean = self._validate(text)
        fact = Fact(self._new_id(clean), clean, "model", False,
                    self._seq)
        self.pending[fact.id] = fact
        return fact

    def approve(self, fact_id: str) -> Fact:
        fact = self.pending.pop(fact_id, None)
        if fact is None:
            raise KeyError(f"brak propozycji {fact_id}")
        if len(self.facts) >= MAX_FACTS:
            self.pending[fact_id] = fact
            raise ValueError("limit faktow pamieci")
        fact.source = "user"  # zatwierdzona zgoda uzytkownika
        self.facts[fact.id] = fact
        return fact

    def reject(self, fact_id: str) -> bool:
        return self.pending.pop(fact_id, None) is not None

    # -- przeglad / edycja / usuwanie ------------------------------
    def review(self) -> dict:
        return {"facts": [f.as_dict() for f in self._ordered()],
                "pending": [f.as_dict() for f in
                            self.pending.values()]}

    def _ordered(self) -> list[Fact]:
        return sorted(self.facts.values(),
                      key=lambda f: (not f.pinned, f.created))

    def edit(self, fact_id: str, text: str) -> Fact:
        fact = self.facts.get(fact_id)
        if fact is None:
            raise KeyError(f"brak faktu {fact_id}")
        fact.text = self._validate(text)
        return fact

    def set_pinned(self, fact_id: str, pinned: bool) -> Fact:
        fact = self.facts.get(fact_id)
        if fact is None:
            raise KeyError(f"brak faktu {fact_id}")
        fact.pinned = bool(pinned)
        return fact

    def delete(self, fact_id: str, confirm: str = "") -> bool:
        if confirm != "USUN":
            raise PermissionError(
                "usuniecie faktu wymaga potwierdzenia USUN")
        return self.facts.pop(fact_id, None) is not None

    def clear(self, confirm: str = "") -> int:
        if confirm != "USUN":
            raise PermissionError(
                "wyczyszczenie pamieci wymaga potwierdzenia USUN")
        count = len(self.facts) + len(self.pending)
        self.facts.clear()
        self.pending.clear()
        return count

    # -- wstrzykiwanie do kontekstu --------------------------------
    def context_block(self, query: str = "",
                      token_budget: int = DEFAULT_TOKEN_BUDGET) -> dict:
        """Blok kontekstu w limicie tokenow; pending nigdy nie wchodzi.

        Kolejnosc: przypiete, potem trafnosc do zapytania (wspolne
        tokeny), potem najnowsze. Zwraca tekst i raport pominiec.
        """
        if token_budget <= 0:
            return {"text": "", "tokens": 0, "included": [],
                    "omitted": [f.id for f in self._ordered()]}
        query_tokens = _tokens(query)
        ranked = sorted(
            self.facts.values(),
            key=lambda f: (not f.pinned,
                           -len(query_tokens & _tokens(f.text)),
                           -f.created))
        header = "Pamiec dlugoterminowa (fakty zatwierdzone):"
        lines: list[str] = []
        included: list[str] = []
        omitted: list[str] = []
        used = estimate_tokens(header)
        for fact in ranked:
            line = f"- {fact.text}"
            cost = estimate_tokens(line)
            if used + cost <= token_budget:
                lines.append(line)
                included.append(fact.id)
                used += cost
            else:
                omitted.append(fact.id)
        text = "\n".join([header] + lines) if lines else ""
        return {"text": text,
                "tokens": estimate_tokens(text) if text else 0,
                "included": included, "omitted": omitted}

    # -- eksport / import ------------------------------------------
    def export(self) -> dict:
        return {"version": 1,
                "facts": [f.as_dict() for f in self._ordered()]}

    @classmethod
    def import_(cls, data: dict) -> "LongTermMemory":
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("nieznany format pamieci")
        memory = cls()
        for row in data.get("facts", []):
            clean = cls._validate(str(row.get("text", "")))
            fact = Fact(str(row["id"]), clean, "user",
                        bool(row.get("pinned", False)),
                        int(row.get("created", 0)))
            memory.facts[fact.id] = fact
            memory._seq = max(memory._seq, fact.created)
        if len(memory.facts) > MAX_FACTS:
            raise ValueError("limit faktow pamieci")
        return memory

    def state_hash(self) -> str:
        rows = [f"{f.id}|{f.text}|{f.pinned}"
                for f in self._ordered()]
        return hashlib.sha256("\n".join(rows).encode()).hexdigest()
