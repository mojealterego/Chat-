"""Model ustawien Chat+ (kod wlasny, stdlib).

Jezyk interfejsu (pl/en), rozmiar tekstu (skala 0.85-1.50,
doklada sie do systemowej skali czcionki Androida) i tryb
ciemny (systemowy/jasny/ciemny). Serializacja do slownika
zgodna z kategoria "ustawienia" eksportu danych
(chatcore/privacy.py); wczytanie fail-closed: nieznane
wartosci odrzucane, brakujace pola = wartosci domyslne.
"""

from __future__ import annotations

from dataclasses import dataclass

from .i18n import LANGUAGES

THEMES = ("system", "light", "dark")
TEXT_SCALE_MIN = 0.85
TEXT_SCALE_MAX = 1.50
TEXT_SCALE_STEP = 0.05


@dataclass(frozen=True)
class AppSettings:
    language: str = "pl"
    text_scale: float = 1.0
    theme: str = "system"

    def validate(self) -> "AppSettings":
        if self.language not in LANGUAGES:
            raise ValueError(f"nieznany jezyk: {self.language}")
        if self.theme not in THEMES:
            raise ValueError(f"nieznany tryb: {self.theme}")
        if not (TEXT_SCALE_MIN <= self.text_scale <= TEXT_SCALE_MAX):
            raise ValueError(
                f"skala tekstu poza zakresem "
                f"{TEXT_SCALE_MIN}-{TEXT_SCALE_MAX}: {self.text_scale}")
        return self

    def effective_dark(self, system_dark: bool) -> bool:
        """Czy faktycznie wlaczony tryb ciemny."""
        self.validate()
        if self.theme == "dark":
            return True
        if self.theme == "light":
            return False
        return bool(system_dark)

    def with_text_scale_step(self, steps: int) -> "AppSettings":
        """Skala przesunieta o kroki, przycieta do zakresu."""
        scale = round(self.text_scale + steps * TEXT_SCALE_STEP, 2)
        scale = max(TEXT_SCALE_MIN, min(TEXT_SCALE_MAX, scale))
        return AppSettings(self.language, scale, self.theme).validate()

    def to_dict(self) -> dict:
        self.validate()
        return {
            "language": self.language,
            "text_scale": self.text_scale,
            "theme": self.theme,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AppSettings":
        if not isinstance(data, dict):
            raise ValueError("ustawienia musza byc slownikiem")
        unknown = set(data) - {"language", "text_scale", "theme"}
        if unknown:
            raise ValueError(f"nieznane pola ustawien: {sorted(unknown)}")
        return cls(
            language=data.get("language", "pl"),
            text_scale=float(data.get("text_scale", 1.0)),
            theme=data.get("theme", "system"),
        ).validate()
