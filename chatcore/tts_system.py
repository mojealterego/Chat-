#!/usr/bin/env python3
"""Systemowy TTS Chat+ — logika własna (stdlib), lustro Androida.

Prawdziwa synteza mowy na urządzeniu idzie przez systemowy silnik
``android.speech.tts.TextToSpeech`` (``SystemTts.kt``): bez wag,
bez intake licencji, offline, koszt 0 zł. Ten moduł jest
wykonywalnym modelem tej samej maszyny stanów, żeby kolejka
wypowiedzi, wybór języka PL/EN, stany błędu i zgody głosowe były
testowalne bez urządzenia:

- stany: ``uninitialized`` -> ``initializing`` -> ``ready`` albo
  uczciwe ``engine_missing`` / ``language_missing`` /
  ``language_unsupported`` / ``error``; po ``shutdown()`` silnik
  nie przyjmuje wypowiedzi (fail-closed, bez udawania mowy),
- kolejka wypowiedzi: tryb ``add`` dokleja na koniec, ``flush``
  przerywa bieżącą i czyści kolejkę (odpowiedniki QUEUE_ADD /
  QUEUE_FLUSH Androida),
- długi tekst dzielony na fragmenty <= ``MAX_CHUNK_CHARS``
  (limit silnika systemowego) po granicach zdań,
- klon głosu (``voice_id``) tylko z aktywną zgodą z
  ``chatcore.voice.ConsentRegistry`` — bez zgody wypowiedź nie
  powstaje; głos systemowy zgody nie wymaga,
- język PL/EN wybierany jawnie; brak danych językowych na
  urządzeniu to osobny stan, nie cicha zamiana na inny język.

Kokoro/Chatterbox/Piper (intake licencji) pozostają opcjonalnym
silnikiem wyższej jakości za tym samym kontraktem; systemowy TTS
zamyka lukę „TTS tylko mock" już teraz.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from chatcore.voice import ConsentRegistry, VoiceConsentError

MAX_CHUNK_CHARS = 180
LANGUAGES = ("pl", "en")

STATE_UNINITIALIZED = "uninitialized"
STATE_INITIALIZING = "initializing"
STATE_READY = "ready"
STATE_ENGINE_MISSING = "engine_missing"
STATE_LANGUAGE_MISSING = "language_missing"
STATE_LANGUAGE_UNSUPPORTED = "language_unsupported"
STATE_ERROR = "error"
STATE_SHUTDOWN = "shutdown"

# Wyniki ustawienia języka, lustro TextToSpeech.LANG_* Androida.
LANG_OK = "ok"
LANG_MISSING_DATA = "missing_data"
LANG_NOT_SUPPORTED = "not_supported"


class TtsError(RuntimeError):
    """Błąd silnika TTS raportowany użytkownikowi, nie ukrywany."""


def split_utterance(text: str,
                    max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Dzieli tekst na fragmenty <= max_chars po granicach zdań.

    Zdanie dłuższe niż limit tnie po słowach; pojedyncze słowo
    dłuższe niż limit tnie twardo. Pusty tekst -> pusta lista.
    """
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    sentences = re.findall(r"[^.!?…]+[.!?…]*\s*", cleaned)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        pieces = [sentence]
        if len(sentence) > max_chars:
            pieces = []
            rest = sentence
            while len(rest) > max_chars:
                cut = rest.rfind(" ", 0, max_chars + 1)
                if cut <= 0:
                    cut = max_chars
                pieces.append(rest[:cut].strip())
                rest = rest[cut:].strip()
            if rest:
                pieces.append(rest)
        for piece in pieces:
            if not current:
                current = piece
            elif len(current) + 1 + len(piece) <= max_chars:
                current = f"{current} {piece}"
            else:
                chunks.append(current)
                current = piece
    if current:
        chunks.append(current)
    return chunks


@dataclass
class Utterance:
    utterance_id: str
    text: str
    language: str
    voice_id: str | None = None
    status: str = "queued"  # queued|speaking|done|error|stopped
    error: str = ""


@dataclass
class SystemTts:
    """Maszyna stanów systemowego TTS (model SystemTts.kt).

    ``engine_available`` i ``language_support`` opisują urządzenie:
    w Androidzie pochodzą z inicjalizacji TextToSpeech i
    ``isLanguageAvailable``; tu wstrzykiwane, żeby testy pokryły
    brak silnika i brak danych językowych bez urządzenia.
    """

    consents: ConsentRegistry = field(default_factory=ConsentRegistry)
    engine_available: bool = True
    language_support: dict = field(
        default_factory=lambda: {"pl": LANG_OK, "en": LANG_OK})
    state: str = STATE_UNINITIALIZED
    language: str = "pl"
    queue: list[Utterance] = field(default_factory=list)
    _counter: int = 0

    def initialize(self, language: str = "pl") -> str:
        """Start silnika; zwraca nowy stan (nigdy nie udaje ready)."""
        if self.state == STATE_SHUTDOWN:
            raise TtsError("TTS po shutdown wymaga nowej instancji")
        if language not in LANGUAGES:
            raise TtsError(f"nieobsługiwany język TTS: {language}")
        self.state = STATE_INITIALIZING
        self.language = language
        if not self.engine_available:
            self.state = STATE_ENGINE_MISSING
            return self.state
        return self._apply_language(language)

    def _apply_language(self, language: str) -> str:
        support = self.language_support.get(language, LANG_NOT_SUPPORTED)
        if support == LANG_OK:
            self.state = STATE_READY
        elif support == LANG_MISSING_DATA:
            self.state = STATE_LANGUAGE_MISSING
        else:
            self.state = STATE_LANGUAGE_UNSUPPORTED
        return self.state

    def set_language(self, language: str) -> str:
        if language not in LANGUAGES:
            raise TtsError(f"nieobsługiwany język TTS: {language}")
        if self.state in (STATE_UNINITIALIZED, STATE_SHUTDOWN,
                          STATE_ENGINE_MISSING):
            raise TtsError(f"TTS niedostępny w stanie {self.state}")
        self.language = language
        return self._apply_language(language)

    def speak(self, text: str, mode: str = "add",
              voice_id: str | None = None) -> list[Utterance]:
        """Kolejkuje wypowiedź; zwraca utworzone fragmenty.

        Fail-closed: silnik niegotowy, pusty tekst albo klon bez
        zgody podnoszą błąd i nic nie trafia do kolejki.
        """
        if mode not in ("add", "flush"):
            raise TtsError(f"nieznany tryb kolejki TTS: {mode}")
        if self.state != STATE_READY:
            raise TtsError(
                f"TTS niegotowy (stan {self.state}); nic nie powiedziano")
        if voice_id is not None:
            # Zgoda przed kolejkowaniem — jak w voice_pipeline.
            self.consents.require(voice_id)
        chunks = split_utterance(text)
        if not chunks:
            raise TtsError("TTS wymaga niepustego tekstu")
        if mode == "flush":
            for pending in self.queue:
                if pending.status in ("queued", "speaking"):
                    pending.status = "stopped"
            self.queue = [u for u in self.queue
                          if u.status not in ("queued", "speaking")]
        created = []
        for chunk in chunks:
            self._counter += 1
            utterance = Utterance(
                utterance_id=f"chatplus-tts-{self._counter}",
                text=chunk, language=self.language, voice_id=voice_id)
            self.queue.append(utterance)
            created.append(utterance)
        return created

    def on_utterance_done(self, utterance_id: str) -> None:
        self._finish(utterance_id, "done")

    def on_utterance_error(self, utterance_id: str, error: str) -> None:
        self._finish(utterance_id, "error", error)

    def _finish(self, utterance_id: str, status: str,
                error: str = "") -> None:
        for utterance in self.queue:
            if utterance.utterance_id == utterance_id:
                utterance.status = status
                utterance.error = error
                return
        raise TtsError(f"nieznana wypowiedź TTS: {utterance_id}")

    def stop(self) -> int:
        """Przerywa mowę i czyści kolejkę; zwraca liczbę przerwanych."""
        stopped = 0
        for utterance in self.queue:
            if utterance.status in ("queued", "speaking"):
                utterance.status = "stopped"
                stopped += 1
        self.queue = [u for u in self.queue
                      if u.status not in ("queued", "speaking")]
        return stopped

    def shutdown(self) -> None:
        self.stop()
        self.state = STATE_SHUTDOWN

    @property
    def pending(self) -> list[Utterance]:
        return [u for u in self.queue
                if u.status in ("queued", "speaking")]
