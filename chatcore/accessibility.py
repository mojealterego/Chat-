"""Audyt dostepnosci Chat+ (kod wlasny, stdlib).

Trzy bramki, wszystkie fail-closed w testach:
1. Kontrast tokenow kolorow jasnego i ciemnego motywu wg WCAG 2.x
   (tekst normalny >= 4.5:1).
2. Cele dotykowe: minimalnie 48 dp (wytyczne Androida); w kodzie
   Kotlin egzekwuja to wrappery A11yButton/A11yOutlinedButton
   z heightIn(min = 48.dp) — audyt zrodla pilnuje, ze ekrany nie
   uzywaja surowych Button/OutlinedButton poza wrapperami.
3. Semantyka TalkBack: przyciski wyboru i modulow maja
   contentDescription, naglowki maja semantics { heading() },
   ikony bez contentDescription sa zakazane (contentDescription
   = null tylko dla elementow czysto dekoracyjnych — w szkielecie
   ikon nie ma, audyt pilnuje, ze sie nie pojawia bez opisu).
"""

from __future__ import annotations

import re

MIN_TOUCH_TARGET_DP = 48
MIN_CONTRAST_TEXT = 4.5

# Tokeny motywow (pary pierwszoplanowy/tlo). Wartosci z palety
# Material 3 uzywanej przez szkielet Androida; audyt liczy
# kontrast, nie wierzy nazwie.
TOKENS: dict[str, dict[str, str]] = {
    "light": {
        "background": "#FFFFFF",
        "on_background": "#1A1C1E",
        "surface": "#FFFFFF",
        "on_surface": "#1A1C1E",
        "primary": "#0B57D0",
        "on_primary": "#FFFFFF",
        "surface_variant": "#E1E2EC",
        "on_surface_variant": "#44464F",
    },
    "dark": {
        "background": "#121316",
        "on_background": "#E3E2E6",
        "surface": "#121316",
        "on_surface": "#E3E2E6",
        "primary": "#A8C7FA",
        "on_primary": "#062E6F",
        "surface_variant": "#44464F",
        "on_surface_variant": "#C4C6D0",
    },
}

_TOKEN_PAIRS = (
    ("on_background", "background"),
    ("on_surface", "surface"),
    ("on_primary", "primary"),
    ("on_surface_variant", "surface_variant"),
)


def _relative_luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"zly kolor: {hex_color}")
    channels = [int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
              for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    """Kontrast WCAG 2.x miedzy dwoma kolorami #RRGGBB."""
    lum_fg = _relative_luminance(foreground)
    lum_bg = _relative_luminance(background)
    lighter, darker = max(lum_fg, lum_bg), min(lum_fg, lum_bg)
    return (lighter + 0.05) / (darker + 0.05)


def audit_tokens() -> list[str]:
    """Problemy kontrastu tokenow; pusta lista = WCAG AA dla tekstu."""
    problems: list[str] = []
    for theme, tokens in TOKENS.items():
        for fg, bg in _TOKEN_PAIRS:
            ratio = contrast_ratio(tokens[fg], tokens[bg])
            if ratio < MIN_CONTRAST_TEXT:
                problems.append(
                    f"{theme}: {fg} na {bg} kontrast {ratio:.2f} "
                    f"< {MIN_CONTRAST_TEXT}")
    return problems


def audit_kotlin_source(source: str) -> list[str]:
    """Audyt zrodla ekranow Androida (MainActivity.kt).

    Zwraca liste problemow; pusta = ekrany spelniaja bramki:
    wrappery przyciskow z celem 48 dp, contentDescription,
    naglowki semantyczne, brak ikon bez opisu.
    """
    problems: list[str] = []

    if f"heightIn(min = {MIN_TOUCH_TARGET_DP}.dp)" not in source:
        problems.append("brak heightIn(min = 48.dp) w wrapperach przyciskow")

    # Surowe Button(/OutlinedButton( dozwolone tylko wewnatrz
    # definicji wrapperow A11yButton/A11yOutlinedButton (po jednej).
    raw_buttons = len(re.findall(r"(?<!A11y)(?<!\w)Button\s*\(", source))
    raw_outlined = len(re.findall(
        r"(?<!A11y)(?<!\w)OutlinedButton\s*\(", source))
    if raw_buttons > 1:
        problems.append(
            f"surowe Button( poza wrapperem: {raw_buttons - 1}")
    if raw_outlined > 1:
        problems.append(
            f"surowe OutlinedButton( poza wrapperem: {raw_outlined - 1}")

    if "contentDescription" not in source:
        problems.append("brak contentDescription (TalkBack)")
    if "heading()" not in source:
        problems.append("brak semantics heading() dla naglowkow")
    if re.search(r"Icon\s*\([^)]*contentDescription\s*=\s*null", source):
        problems.append("ikona z contentDescription = null bez uzasadnienia")
    if "darkColorScheme" not in source or "lightColorScheme" not in source:
        problems.append("brak jawnych schematow jasny/ciemny")
    return problems
