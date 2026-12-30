"""Opcjonalny adapter chmurowy BYOK (wzorzec z intake PDF Bridge).

Domyslnie wylaczony. Klucz tylko przez resolver (Keystore/env),
nigdy w repo/logach. Bramki: confirmOverUsd, budzet sesji,
circuit breaker, cache, walidacja wyjscia. Transport wstrzykiwany;
mock offline do testow. Kod wlasny.
"""
import hashlib


class CloudBlocked(Exception):
    pass


class CloudAdapter:
    def __init__(self, transport=None, key_resolver=None, enabled=False,
                 provider="byok", model=None, budget_usd=1.0,
                 confirm_over_usd=0.10, max_retries=2,
                 breaker_threshold=3):
        self.transport = transport
        self.key_resolver = key_resolver
        self.enabled = enabled
        self.provider = provider
        self.model = model
        self.budget_usd = budget_usd
        self.confirm_over_usd = confirm_over_usd
        self.max_retries = max_retries
        self.breaker_threshold = breaker_threshold
        self.spent_usd = 0.0
        self.failures = 0
        self.cache = {}

    @property
    def breaker_open(self):
        return self.failures >= self.breaker_threshold

    def complete(self, prompt, estimated_cost_usd=0.0, confirmed=False):
        if not self.enabled:
            raise CloudBlocked("adapter chmurowy wylaczony (domyslnie off)")
        if self.breaker_open:
            raise CloudBlocked("circuit breaker otwarty po bledach")
        if estimated_cost_usd > self.confirm_over_usd and not confirmed:
            raise CloudBlocked(
                "koszt %.4f USD powyzej progu confirmOverUsd %.4f - "
                "wymagane potwierdzenie czlowieka"
                % (estimated_cost_usd, self.confirm_over_usd))
        if self.spent_usd + estimated_cost_usd > self.budget_usd:
            raise CloudBlocked("budzet sesji %.4f USD przekroczony"
                               % self.budget_usd)
        cache_key = hashlib.sha256(
            ("%s|%s|%s" % (self.provider, self.model, prompt))
            .encode("utf-8")).hexdigest()
        if cache_key in self.cache:
            return {"text": self.cache[cache_key], "cached": True,
                    "cost_usd": 0.0}
        key = self.key_resolver() if self.key_resolver else None
        if not key:
            raise CloudBlocked("brak klucza BYOK w Keystore/env")
        if self.transport is None:
            raise CloudBlocked("brak transportu dostawcy")
        last_error = None
        for _ in range(self.max_retries + 1):
            try:
                text = self.transport(prompt, key, self.model)
                break
            except Exception as exc:  # transport dostawcy
                last_error = exc
        else:
            self.failures += 1
            raise CloudBlocked("transport dostawcy: %s" % last_error)
        if not isinstance(text, str) or not text.strip():
            self.failures += 1
            raise CloudBlocked("wyjscie dostawcy puste/niepoprawne")
        self.failures = 0
        self.spent_usd += estimated_cost_usd
        self.cache[cache_key] = text
        return {"text": text, "cached": False,
                "cost_usd": estimated_cost_usd}


def mock_transport(prompt, key, model):
    return "mock-byok: " + prompt[:80]
