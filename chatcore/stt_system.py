#!/usr/bin/env python3
"""Systemowe STT Chat+ — logika własna (stdlib), lustro Androida.

Prawdziwe rozpoznawanie mowy na urządzeniu idzie przez systemową
usługę ``android.speech.SpeechRecognizer`` (``SystemStt.kt``):
bez wag, bez intake licencji, koszt 0 zł. Ten moduł jest
wykonywalnym modelem tej samej maszyny stanów, żeby uprawnienie
mikrofonu, wybór języka PL/EN, wyniki częściowe/końcowe, Stop,
anulowanie i stany błędu były testowalne bez urządzenia:

- stany: ``idle`` -> ``listening`` -> ``idle`` (wynik końcowy)
  albo uczciwe ``engine_missing`` (brak usługi rozpoznawania),
  ``permission_missing`` (brak RECORD_AUDIO), ``network_error``,
  ``no_match``, ``language_unsupported`` i ``error``; po
  ``destroy()`` silnik nie przyjmuje sesji (fail-closed, bez
  udawania rozpoznawania),
- uprawnienie mikrofonu sprawdzane przed startem sesji; brak
  uprawnienia to osobny stan — UI prosi o nie tylko po akcji
  użytkownika (przycisk Słuchaj), nigdy przy wejściu na ekran,
- wyniki częściowe (partial) nadpisują się w trakcie sesji,
  wynik końcowy zamyka sesję; ``stop()`` kończy nasłuch i czeka
  na wynik końcowy, ``cancel()`` porzuca sesję bez wyniku,
- audio nie jest nagrywane ani zapisywane: przez kontrakt
  przechodzi wyłącznie tekst (częściowy i końcowy). Czy usługa
  systemowa przetwarza mowę lokalnie, czy sieciowo, zależy od
  urządzenia i jej ustawień — aplikacja tego nie ukrywa w UI,
- język PL/EN wybierany jawnie z ustawień; usługa, która języka
  nie obsługuje, zwraca osobny błąd, nie cichą zamianę języka.

whisper.cpp (intake licencji i wag) pozostaje opcjonalnym
silnikiem offline za tym samym kontraktem; transkrypcja plików
WAV w kolejce ``voice_pipeline.py`` nadal idzie mockiem offline
i nie udaje rozpoznawania — systemowe STT zamyka lukę „STT tylko
mock" dla mowy na żywo z mikrofonu.
"""
from __future__ import annotations

from dataclasses import dataclass

LANGUAGES = ("pl", "en")
# Tagi BCP-47 przekazywane usłudze jako EXTRA_LANGUAGE.
LANGUAGE_TAGS = {"pl": "pl-PL", "en": "en-US"}

STATE_IDLE = "idle"
STATE_LISTENING = "listening"
STATE_ENGINE_MISSING = "engine_missing"
STATE_PERMISSION_MISSING = "permission_missing"
STATE_NETWORK_ERROR = "network_error"
STATE_NO_MATCH = "no_match"
STATE_LANGUAGE_UNSUPPORTED = "language_unsupported"
STATE_ERROR = "error"
STATE_DESTROYED = "destroyed"

# Kody błędów SpeechRecognizer.ERROR_* Androida (1–13).
ERROR_NETWORK_TIMEOUT = 1
ERROR_NETWORK = 2
ERROR_AUDIO = 3
ERROR_SERVER = 4
ERROR_CLIENT = 5
ERROR_SPEECH_TIMEOUT = 6
ERROR_NO_MATCH = 7
ERROR_RECOGNIZER_BUSY = 8
ERROR_INSUFFICIENT_PERMISSIONS = 9
ERROR_TOO_MANY_REQUESTS = 10
ERROR_SERVER_DISCONNECTED = 11
ERROR_LANGUAGE_NOT_SUPPORTED = 12
ERROR_LANGUAGE_UNAVAILABLE = 13

_ERROR_STATES = {
    ERROR_NETWORK_TIMEOUT: STATE_NETWORK_ERROR,
    ERROR_NETWORK: STATE_NETWORK_ERROR,
    ERROR_SERVER_DISCONNECTED: STATE_NETWORK_ERROR,
    ERROR_SPEECH_TIMEOUT: STATE_NO_MATCH,
    ERROR_NO_MATCH: STATE_NO_MATCH,
    ERROR_INSUFFICIENT_PERMISSIONS: STATE_PERMISSION_MISSING,
    ERROR_LANGUAGE_NOT_SUPPORTED: STATE_LANGUAGE_UNSUPPORTED,
    ERROR_LANGUAGE_UNAVAILABLE: STATE_LANGUAGE_UNSUPPORTED,
}


def state_for_error(code: int) -> str:
    """Mapuje kod błędu usługi na uczciwy stan UI (lustro Kotlin)."""
    return _ERROR_STATES.get(code, STATE_ERROR)


class SttError(RuntimeError):
    """Błąd STT raportowany użytkownikowi, nie ukrywany."""


@dataclass
class SystemStt:
    """Maszyna stanów systemowego STT (model SystemStt.kt).

    ``service_available`` i ``permission_granted`` opisują
    urządzenie: w Androidzie pochodzą z
    ``SpeechRecognizer.isRecognitionAvailable`` i sprawdzenia
    RECORD_AUDIO; tu wstrzykiwane, żeby testy pokryły brak
    usługi i brak uprawnienia bez urządzenia.
    """

    service_available: bool = True
    permission_granted: bool = True
    state: str = STATE_IDLE
    language: str = "pl"
    partial_text: str = ""
    final_text: str = ""
    _stopping: bool = False

    @property
    def listening(self) -> bool:
        return self.state == STATE_LISTENING

    def set_language(self, language: str) -> str:
        """Język z ustawień PL/EN; zmiana w trakcie sesji ją anuluje.

        Usługa rozpoznaje w języku ustawionym przy starcie sesji,
        więc kontynuowanie po zmianie udawałoby nowy język.
        """
        if language not in LANGUAGES:
            raise SttError(f"nieobsługiwany język STT: {language}")
        if self.state == STATE_DESTROYED:
            raise SttError("STT po destroy wymaga nowej instancji")
        if language != self.language and self.listening:
            self.cancel()
        self.language = language
        return self.state

    def start(self, language: str | None = None) -> str:
        """Start sesji; zwraca nowy stan (nigdy nie udaje słuchania).

        Fail-closed: brak usługi albo brak uprawnienia to osobne
        stany i sesja nie powstaje. Uprawnienie nadaje wyłącznie
        użytkownik w systemowym dialogu — tu tylko odczyt stanu.
        """
        if self.state == STATE_DESTROYED:
            raise SttError("STT po destroy wymaga nowej instancji")
        if language is not None:
            if language not in LANGUAGES:
                raise SttError(f"nieobsługiwany język STT: {language}")
            self.language = language
        if self.listening:
            raise SttError("STT już słucha; najpierw Stop albo Anuluj")
        if not self.service_available:
            self.state = STATE_ENGINE_MISSING
            return self.state
        if not self.permission_granted:
            self.state = STATE_PERMISSION_MISSING
            return self.state
        self.partial_text = ""
        self._stopping = False
        self.state = STATE_LISTENING
        return self.state

    def on_partial(self, text: str) -> None:
        """Wynik częściowy nadpisuje poprzedni; poza sesją ignorowany."""
        if self.listening:
            self.partial_text = text.strip()

    def on_final(self, text: str) -> str:
        """Wynik końcowy zamyka sesję; pusty wynik to brak dopasowania."""
        if not self.listening:
            raise SttError("wynik STT poza sesją słuchania")
        cleaned = text.strip()
        self.partial_text = ""
        self._stopping = False
        if not cleaned:
            self.state = STATE_NO_MATCH
            return self.state
        self.final_text = cleaned
        self.state = STATE_IDLE
        return self.state

    def on_error(self, code: int) -> str:
        """Błąd usługi zamyka sesję uczciwym stanem (sieć, brak
        dopasowania, język, uprawnienie albo ogólny błąd)."""
        if not self.listening:
            raise SttError("błąd STT poza sesją słuchania")
        self.partial_text = ""
        self._stopping = False
        self.state = state_for_error(code)
        return self.state

    def stop(self) -> str:
        """Stop: koniec nasłuchu, usługa jeszcze zwraca wynik końcowy.

        Sesja zostaje w stanie listening do on_final/on_error —
        jak stopListening() Androida.
        """
        if self.listening:
            self._stopping = True
        return self.state

    @property
    def stopping(self) -> bool:
        return self._stopping

    def cancel(self) -> str:
        """Anulowanie porzuca sesję bez wyniku (cancel() Androida)."""
        if self.listening:
            self.partial_text = ""
            self._stopping = False
            self.state = STATE_IDLE
        return self.state

    def destroy(self) -> None:
        """Zwolnienie zasobów usługi; potem start jest odrzucany."""
        self.cancel()
        self.state = STATE_DESTROYED
