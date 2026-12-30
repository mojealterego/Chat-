#!/usr/bin/env python3
"""Kontrakt głosowy STT/TTS (kod własny, fala 2).

Pozycje głosowe fali 2 (LocalAI, agents-voice, breeze-tts,
elevenlabs-android, OmniVoice, OpenVoice, VoxCPM, sannabotapp,
Uncensored-Local-Studio) wchodzą wyłącznie przez ten kontrakt:
silnik lokalny (whisper.cpp/Kokoro po intake licencji) albo API BYOK
użytkownika — klucze nigdy w repo ani APK. Tu: walidacja WAV,
mock STT/TTS offline (placeholder-first) i rejestr zgód głosowych
(klonowanie głosu tylko z udokumentowaną zgodą właściciela głosu).
"""
import hashlib
import struct
import wave


class VoiceConsentError(Exception):
    pass


class ConsentRegistry:
    """Zgody na klonowanie głosu; bez zgody synteza klonu jest blokowana."""

    def __init__(self):
        self._consents = {}

    def grant(self, voice_id, owner, scope="klonowanie głosu w Chat+"):
        if not voice_id or not owner:
            raise VoiceConsentError("zgoda wymaga voice_id i właściciela")
        self._consents[voice_id] = {"owner": owner, "scope": scope,
                                    "revoked": False}

    def revoke(self, voice_id):
        if voice_id in self._consents:
            self._consents[voice_id]["revoked"] = True

    def require(self, voice_id):
        c = self._consents.get(voice_id)
        if not c or c["revoked"]:
            raise VoiceConsentError(
                f"brak aktywnej zgody na głos: {voice_id}")


def wav_info(path):
    """Metadane WAV + walidacja nagłówka; rzuca ValueError dla nie-WAV."""
    try:
        with wave.open(path, "rb") as w:
            frames = w.getnframes()
            rate = w.getframerate()
            return {"channels": w.getnchannels(), "sample_rate": rate,
                    "sample_width": w.getsampwidth(), "frames": frames,
                    "seconds": round(frames / rate, 3) if rate else 0}
    except (wave.Error, EOFError) as exc:
        raise ValueError(f"nieprawidłowy plik WAV: {path}") from exc


class MockVoiceEngine:
    """Offline placeholder kontraktu VoiceEngine (STT/TTS).

    transcribe zwraca deterministyczny znacznik z hasha audio (nie
    udaje rozpoznawania mowy), synthesize pisze ciszę o długości
    proporcjonalnej do tekstu. Prawdziwy silnik wpina się tym samym
    interfejsem po intake licencji.
    """

    def __init__(self, consents=None):
        self.consents = consents or ConsentRegistry()

    def transcribe(self, wav_path):
        info = wav_info(wav_path)
        with open(wav_path, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()[:8]
        return (f"[mock-stt {info['seconds']}s sha:{digest}] "
                "transkrypcja placeholder — podepnij silnik STT po intake")

    def synthesize(self, text, wav_path, voice_id=None):
        if voice_id is not None:
            self.consents.require(voice_id)
        seconds = max(0.3, len(text) / 15.0)
        rate = 16000
        frames = int(seconds * rate)
        with wave.open(wav_path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(struct.pack("<%dh" % frames, *([0] * frames)))
        return wav_info(wav_path)
