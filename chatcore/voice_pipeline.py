#!/usr/bin/env python3
"""Potok głosu Chat+ — kod własny (własne zamienniki, cd.).

Kolejka STT/TTS na kontrakcie z chatcore/voice.py: normalizacja PL
pod TTS (gamebuilder/audio.py), deduplikacja zadań po hashu,
zgody głosowe fail-closed sprawdzane przed kolejkowaniem syntezy
klonu oraz manifest wyników z hashami. Prawdziwy silnik (whisper.cpp/
Kokoro po intake licencji, Piper jako proces zewnętrzny) wpina się
tym samym interfejsem; mock offline kolejki plików nie udaje
rozpoznawania mowy. Mowa na żywo z mikrofonu idzie prawdziwym STT
systemowym Androida (chatcore/stt_system.py, SystemStt.kt), a
synteza prawdziwym TTS systemowym (chatcore/tts_system.py).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

from chatcore.voice import ConsentRegistry, MockVoiceEngine, VoiceConsentError

try:  # normalizacja PL z Game Buildera (punkt 8)
    from gamebuilder.audio import estimate_seconds, normalize_pl, split_chunks
except Exception:  # pragma: no cover - awaryjny fallback bez gamebuilder
    def normalize_pl(text: str) -> str:
        return " ".join(text.split())

    def split_chunks(text: str, max_chars: int = 180) -> list[str]:
        return [text[i:i + max_chars]
                for i in range(0, len(text), max_chars)] or [""]

    def estimate_seconds(text: str) -> float:
        return round(max(0.3, len(text) / 15.0), 3)


@dataclass
class VoiceJob:
    kind: str                      # "stt" | "tts"
    source: str = ""               # ścieżka WAV dla STT
    text: str = ""                 # tekst oryginalny dla TTS
    normalized: str = ""           # tekst po normalizacji PL
    chunks: list[str] = field(default_factory=list)
    voice_id: str | None = None    # klon głosu (wymaga zgody)
    status: str = "queued"         # queued|done|failed
    result: dict = field(default_factory=dict)
    error: str = ""

    @property
    def key(self) -> str:
        raw = "|".join([self.kind, self.source, self.normalized,
                        self.voice_id or ""])
        return hashlib.sha256(raw.encode()).hexdigest()


class VoicePipeline:
    """Kolejka STT/TTS z deduplikacją i zgodami fail-closed."""

    def __init__(self, engine=None, consents: ConsentRegistry | None = None):
        self.consents = consents or ConsentRegistry()
        self.engine = engine or MockVoiceEngine(self.consents)
        self.jobs: list[VoiceJob] = []

    def _add(self, job: VoiceJob) -> VoiceJob:
        for existing in self.jobs:
            if existing.key == job.key:
                return existing
        self.jobs.append(job)
        return job

    def enqueue_stt(self, wav_path: str) -> VoiceJob:
        if not wav_path:
            raise ValueError("STT wymaga ścieżki WAV")
        return self._add(VoiceJob(kind="stt", source=wav_path))

    def enqueue_tts(self, text: str,
                    voice_id: str | None = None) -> VoiceJob:
        if not text.strip():
            raise ValueError("TTS wymaga niepustego tekstu")
        if voice_id is not None:
            # Zgoda sprawdzana przed kolejkowaniem — fail-closed,
            # zadanie bez zgody w ogóle nie powstaje.
            self.consents.require(voice_id)
        normalized = normalize_pl(text)
        return self._add(VoiceJob(
            kind="tts", text=text, normalized=normalized,
            chunks=split_chunks(normalized), voice_id=voice_id))

    def run(self, out_dir: str) -> dict:
        """Wykonuje kolejkę; zwraca manifest wyników (JSON-owalny)."""
        import os
        os.makedirs(out_dir, exist_ok=True)
        done = failed = 0
        for job in self.jobs:
            if job.status == "done":
                done += 1
                continue
            try:
                if job.kind == "stt":
                    job.result = {
                        "transcript": self.engine.transcribe(job.source)}
                else:
                    wav = os.path.join(out_dir, f"tts-{job.key[:12]}.wav")
                    info = self.engine.synthesize(
                        job.normalized, wav, voice_id=job.voice_id)
                    with open(wav, "rb") as fh:
                        digest = hashlib.sha256(fh.read()).hexdigest()
                    job.result = {
                        "wav": wav, "sha256": digest, "info": info,
                        "estimated_seconds": estimate_seconds(job.normalized),
                        "chunks": len(job.chunks)}
                job.status, job.error = "done", ""
                done += 1
            except Exception as exc:  # silnik/zgoda — raport, nie cisza
                job.status, job.error = "failed", str(exc)
                failed += 1
        return {
            "done": done, "failed": failed, "total": len(self.jobs),
            "jobs": [
                {"kind": j.kind, "status": j.status, "error": j.error,
                 "source": j.source, "normalized": j.normalized,
                 "voice_id": j.voice_id, "result": j.result}
                for j in self.jobs],
        }

    def manifest_json(self, out_dir: str) -> str:
        return json.dumps(self.run(out_dir), ensure_ascii=False,
                          indent=2, sort_keys=True)
