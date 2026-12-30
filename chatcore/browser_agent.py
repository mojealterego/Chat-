#!/usr/bin/env python3
"""Wlasny agent przegladarki Chat+ (zamiennik browser-use z intake;
MIT, ale implementujemy wlasny kontrakt, kodu nie kopiujemy).

Kontrakt krokow: plan to lista krokow {action, ...}:
  goto(url) / click(selector) / type(selector, text) /
  extract(selector?) / submit(selector) / pay(selector, amount_usd?) /
  send(selector)
Limity: max_steps, dozwolone domeny (allowlist, pusta = tylko mock),
limit kosztu. Akcje platne i wysylka (pay/submit/send) wymagaja zgody
czlowieka przez callback confirm(step) -> bool; brak callbacku albo
odmowa = fail-closed, krok nie jest wykonywany i plan staje.
Mock strony: MockBrowser z paginami {url: {title, text, links,
elements}} — deterministyczny, offline, do testow i podgladu planu
przed podlaczeniem prawdziwej przegladarki na urzadzeniu.
"""
from dataclasses import dataclass, field
from urllib.parse import urlparse

ACTIONS = ("goto", "click", "type", "extract", "submit", "pay", "send")
# akcje wymagajace zgody czlowieka przed wykonaniem
CONFIRM_ACTIONS = ("pay", "submit", "send")


@dataclass
class BrowserLimits:
    max_steps: int = 20
    allowed_domains: tuple = ()      # pusta = tylko adresy mocka (mock://)
    max_cost_usd: float = 0.0        # twardy limit kosztu planu (0 zl start)


@dataclass
class StepResult:
    index: int
    action: str
    ok: bool
    detail: str = ""
    data: object = None


@dataclass
class BrowserRun:
    ok: bool = False
    steps: list = field(default_factory=list)   # list[StepResult]
    extracted: list = field(default_factory=list)
    cost_usd: float = 0.0
    blocked: str = ""                # powod zatrzymania (limit/bramka/blad)


class MockBrowser:
    """Deterministyczna strona mock: url -> {title, text, links, elements}.
    links: {selector: url}; elements: {selector: tekst}."""

    def __init__(self, pages=None):
        self.pages = pages or {}
        self.current = None
        self.typed = {}
        self.submitted = []

    def goto(self, url):
        if url not in self.pages:
            raise KeyError(f"brak strony mock: {url}")
        self.current = url
        return self.pages[url]

    def page(self):
        if self.current is None:
            raise RuntimeError("brak otwartej strony")
        return self.pages[self.current]

    def click(self, selector):
        links = self.page().get("links", {})
        if selector not in links:
            raise KeyError(f"brak elementu do klikniecia: {selector}")
        return self.goto(links[selector])

    def type_text(self, selector, text):
        if selector not in self.page().get("elements", {}):
            raise KeyError(f"brak pola: {selector}")
        self.typed[selector] = text

    def extract(self, selector=None):
        page = self.page()
        if selector is None:
            return page.get("text", "")
        elements = page.get("elements", {})
        if selector not in elements:
            raise KeyError(f"brak elementu: {selector}")
        return elements[selector]

    def submit(self, selector):
        self.submitted.append((self.current, selector, dict(self.typed)))
        return "wyslano (mock)"


def validate_plan(plan):
    """Walidacja kontraktu krokow przed wykonaniem. Zwraca liste bledow."""
    errors = []
    if not isinstance(plan, list) or not plan:
        return ["plan musi byc niepusta lista krokow"]
    for i, step in enumerate(plan):
        if not isinstance(step, dict):
            errors.append(f"krok {i}: nie jest obiektem")
            continue
        action = step.get("action")
        if action not in ACTIONS:
            errors.append(f"krok {i}: nieznana akcja {action!r}")
            continue
        if action == "goto" and not step.get("url"):
            errors.append(f"krok {i}: goto wymaga url")
        if action in ("click", "submit", "pay", "send") \
                and not step.get("selector"):
            errors.append(f"krok {i}: {action} wymaga selector")
        if action == "type" and (not step.get("selector")
                                 or "text" not in step):
            errors.append(f"krok {i}: type wymaga selector i text")
        if action == "pay":
            amount = step.get("amount_usd", 0)
            if not isinstance(amount, (int, float)) or amount < 0:
                errors.append(f"krok {i}: pay amount_usd musi byc >= 0")
    return errors


class BrowserAgent:
    """Wykonuje plan krokow na przegladarce (mock albo adapter
    urzadzenia o tym samym interfejsie), egzekwujac limity i bramke
    zgody czlowieka przed akcja platna/wysylka."""

    def __init__(self, browser, limits=None, confirm=None):
        self.browser = browser
        self.limits = limits or BrowserLimits()
        # confirm(step) -> bool; brak = odmowa (fail-closed)
        self.confirm = confirm

    def _domain_ok(self, url):
        parsed = urlparse(url)
        if parsed.scheme == "mock":
            return True
        host = parsed.hostname or ""
        return any(host == d or host.endswith("." + d)
                   for d in self.limits.allowed_domains)

    def run(self, plan):
        result = BrowserRun()
        errors = validate_plan(plan)
        if errors:
            result.blocked = "bledny plan: " + "; ".join(errors)
            return result
        if len(plan) > self.limits.max_steps:
            result.blocked = (f"limit krokow: plan ma {len(plan)}, "
                              f"max {self.limits.max_steps}")
            return result
        for i, step in enumerate(plan):
            action = step["action"]
            if action in CONFIRM_ACTIONS:
                approved = bool(self.confirm and self.confirm(step))
                if not approved:
                    result.blocked = (f"krok {i} ({action}): brak zgody "
                                      "czlowieka (fail-closed)")
                    result.steps.append(StepResult(
                        i, action, False, "brak zgody czlowieka"))
                    return result
            if action == "pay":
                amount = float(step.get("amount_usd", 0))
                if result.cost_usd + amount > self.limits.max_cost_usd:
                    result.blocked = (f"krok {i} (pay): koszt {amount} USD "
                                      "przekracza limit "
                                      f"{self.limits.max_cost_usd} USD")
                    result.steps.append(StepResult(
                        i, action, False, "limit kosztu"))
                    return result
                result.cost_usd += amount
            try:
                data = self._execute(step, result)
            except (KeyError, RuntimeError) as exc:
                result.blocked = f"krok {i} ({action}): {exc}"
                result.steps.append(StepResult(i, action, False, str(exc)))
                return result
            result.steps.append(StepResult(i, action, True, data=data))
        result.ok = True
        return result

    def _execute(self, step, result):
        action = step["action"]
        if action == "goto":
            url = step["url"]
            if not self._domain_ok(url):
                raise RuntimeError(f"domena poza allowlista: {url}")
            page = self.browser.goto(url)
            return page.get("title", url)
        if action == "click":
            page = self.browser.click(step["selector"])
            return page.get("title", "")
        if action == "type":
            self.browser.type_text(step["selector"], step["text"])
            return step["selector"]
        if action == "extract":
            text = self.browser.extract(step.get("selector"))
            result.extracted.append(text)
            return text
        if action in ("submit", "send"):
            return self.browser.submit(step["selector"])
        if action == "pay":
            return self.browser.submit(step["selector"])
        raise RuntimeError(f"nieobslugiwana akcja: {action}")


def demo_browser():
    """Mock strony do demo i testow ekranu."""
    return MockBrowser({
        "mock://start": {
            "title": "Start",
            "text": "Witaj w Chat+",
            "links": {"#cennik": "mock://cennik"},
            "elements": {"#szukaj": ""},
        },
        "mock://cennik": {
            "title": "Cennik",
            "text": "Plan Free: 0 zl",
            "links": {},
            "elements": {"#cena": "0 zl", "#kup": "Kup"},
        },
    })
