#!/usr/bin/env python3
"""Pętla głosowa czatu Chat+ — logika własna (stdlib).

Domknięcie modułu Głos: rozpoznany tekst z prawdziwego STT
systemowego (``chatcore/stt_system.py`` / ``SystemStt.kt``),
po ewentualnej edycji przez użytkownika, wysyłany jest do tej
samej historii czatu, którą pokazuje moduł Czat
(``ChatCard`` w ``AppChatCards.kt``, trwały zapis DataStore),
a ostatnią odpowiedź asystenta z tej historii można odsłuchać
prawdziwym TTS systemowym (``chatcore/tts_system.py`` /
``SystemTts.kt``) w języku z ustawień PL/EN, ze Stop.

Ten moduł jest wykonywalnym modelem tej pętli, testowalnym bez
urządzenia; Android używa tych samych reguł (wspólny helper
``chatExchange``/``lastAssistantText`` w ``AppChatCards.kt``,
karta ``VoiceCard.kt``):

- wysyłka: pusty/whitespace tekst jest odrzucany fail-closed
  (nic nie trafia do historii); edytowany tekst ma pierwszeństwo
  przed surowym wynikiem STT; wiadomość użytkownika i odpowiedź
  dopisywane są jako zwykła para user/assistant,
- odpowiedź daje obecny silnik czatu — domyślnie deterministyczny
  mock (``chatcore/chat.py``), jawnie oznaczony ``[mock, ...]``
  w treści odpowiedzi. Prawdziwa inferencja GGUF (llama.cpp JNI)
  nadal czeka na intake wag i build natywny; pętla głosowa nie
  udaje, że odpowiedź pochodzi z modelu,
- odsłuch: tylko ostatnia niepusta odpowiedź asystenta z historii
  (późniejsze wiadomości użytkownika jej nie kasują); brak takiej
  odpowiedzi albo niegotowy TTS to błąd raportowany użytkownikowi,
  nic nie jest mówione po cichu; tryb ``flush`` przerywa bieżącą
  wypowiedź, ``stop()`` zatrzymuje kolejkę,
- uprawnienie mikrofonu i nagrywanie audio: bez zmian względem
  STT systemowego — mikrofon tylko po akcji użytkownika
  (przycisk Słuchaj), audio nie jest nagrywane ani zapisywane;
  pętla operuje wyłącznie na tekście.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from chatcore.chat import ChatEngine, MockChatEngine
from chatcore.stt_system import SystemStt
from chatcore.tts_system import SystemTts, Utterance


class VoiceLoopError(RuntimeError):
    """Błąd pętli głosowej raportowany użytkownikowi, nie ukrywany."""


def last_assistant_text(history: list[dict]) -> str | None:
    """Ostatnia niepusta odpowiedź asystenta albo None.

    Lustro ``lastAssistantText`` w ``AppChatCards.kt``.
    """
    for message in reversed(history):
        if message.get("role") == "assistant":
            text = str(message.get("text", "")).strip()
            if text:
                return text
    return None


@dataclass
class VoiceLoop:
    """Stan pętli: współdzielona historia czatu + silniki STT/TTS.

    ``history`` to ta sama lista ``{"role", "text"}``, którą
    pokazuje moduł Czat; w Androidzie odpowiednikiem jest
    ``chatHistory`` z DataStore przekazywana do ``VoiceCard``
    razem z ``onAppend`` zapisującym parę wiadomości.
    """

    history: list[dict] = field(default_factory=list)
    engine: ChatEngine = field(default_factory=MockChatEngine)
    stt: SystemStt = field(default_factory=SystemStt)
    tts: SystemTts = field(default_factory=SystemTts)

    @property
    def engine_name(self) -> str:
        """Nazwa obecnego silnika odpowiedzi (mock = uczciwie mock)."""
        return self.engine.name

    def can_send(self, text: str | None = None) -> bool:
        """Czy jest co wysłać (tekst edytowany albo wynik STT)."""
        candidate = self.stt.final_text if text is None else text
        return bool(candidate.strip())

    def send_transcript(
            self, text: str | None = None) -> tuple[dict, dict]:
        """Wysyła rozpoznany/edytowany tekst do czatu.

        Zwraca dopisaną parę (wiadomość użytkownika, odpowiedź
        asystenta). Pusty tekst podnosi ``VoiceLoopError`` i nie
        zmienia historii. Odpowiedź liczy obecny silnik na
        historii sprzed wysyłki — jak ``ChatSession.send``.
        """
        candidate = self.stt.final_text if text is None else text
        cleaned = candidate.strip()
        if not cleaned:
            raise VoiceLoopError(
                "pętla głosowa: pusty tekst — nic nie wysłano do czatu")
        answer = self.engine.reply(self.history, cleaned)
        user_message = {"role": "user", "text": cleaned}
        assistant_message = {"role": "assistant", "text": answer}
        self.history.append(user_message)
        self.history.append(assistant_message)
        return user_message, assistant_message

    def last_answer(self) -> str | None:
        return last_assistant_text(self.history)

    def speak_last_answer(
            self, language: str | None = None) -> list[Utterance]:
        """Odsłuchuje ostatnią odpowiedź asystenta TTS systemowym.

        Język z ustawień PL/EN ustawiany jest przed wypowiedzią;
        brak odpowiedzi albo niegotowy silnik (brak silnika/danych
        językowych) podnoszą błąd i nic nie trafia do kolejki.
        Tryb flush: nowa wypowiedź przerywa bieżącą.
        """
        answer = self.last_answer()
        if answer is None:
            raise VoiceLoopError(
                "pętla głosowa: brak odpowiedzi asystenta w historii "
                "czatu — nie ma czego odsłuchać")
        if language is not None and language != self.tts.language:
            self.tts.set_language(language)
        return self.tts.speak(answer, mode="flush")

    def stop_speaking(self) -> int:
        """Stop TTS: przerywa mowę i czyści kolejkę wypowiedzi."""
        return self.tts.stop()
