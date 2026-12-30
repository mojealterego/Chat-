#!/usr/bin/env python3
"""Potok wideo Chat+ — kod własny (własne zamienniki, cd.).

Rozwinięcie kontraktu z chatcore/video.py: oś czasu z operacjami
montażu (dopisywanie ripple, przycinanie, usuwanie z przesunięciem),
napisy z walidacją czytelności (SRT w obie strony) i pakiet eksportu
EDL + JSON + SRT dla adaptera zewnętrznego studia (Shotcut/Kdenlive
GPL wyłącznie za zaporą IPC/MCP; tu żyje tylko model i eksport).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from chatcore.video import Shot, VideoTimeline

MAX_CPS = 21.0          # znaków na sekundę — granica czytelności napisów
MIN_CUE_S = 0.8         # najkrótszy sensowny czas napisu


@dataclass
class Cue:
    start_s: float
    end_s: float
    text: str

    @property
    def duration_s(self) -> float:
        return round(self.end_s - self.start_s, 6)

    @property
    def cps(self) -> float:
        return len(self.text) / self.duration_s if self.duration_s else 999.0


def validate_cues(cues: list[Cue]) -> list[str]:
    errors = []
    ordered = sorted(cues, key=lambda c: c.start_s)
    for cue in ordered:
        if cue.end_s <= cue.start_s:
            errors.append(f"napis {cue.start_s}: koniec <= początek")
        elif cue.duration_s < MIN_CUE_S:
            errors.append(f"napis {cue.start_s}: krótszy niż {MIN_CUE_S}s")
        if cue.cps > MAX_CPS:
            errors.append(
                f"napis {cue.start_s}: {cue.cps:.0f} zn/s > {MAX_CPS:.0f}")
        if not cue.text.strip():
            errors.append(f"napis {cue.start_s}: pusty tekst")
    for prev, cur in zip(ordered, ordered[1:]):
        if cur.start_s < prev.end_s - 1e-9:
            errors.append(f"napisy nachodzą: {prev.start_s} / {cur.start_s}")
    return errors


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cues_to_srt(cues: list[Cue]) -> str:
    blocks = []
    for i, cue in enumerate(sorted(cues, key=lambda c: c.start_s), 1):
        blocks.append(f"{i}\n{_srt_time(cue.start_s)} --> "
                      f"{_srt_time(cue.end_s)}\n{cue.text.strip()}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


_SRT_RE = re.compile(
    r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def cues_from_srt(text: str) -> list[Cue]:
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        match = None
        for idx, line in enumerate(lines):
            match = _SRT_RE.search(line)
            if match:
                body = " ".join(lines[idx + 1:])
                break
        if not match:
            continue
        g = [int(x) for x in match.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append(Cue(start, end, body))
    return cues


@dataclass
class VideoPipeline:
    """Oś czasu + napisy + operacje montażu i pakiet eksportu."""
    timeline: VideoTimeline
    cues: list[Cue] = field(default_factory=list)

    def append_shot(self, source: str, in_s: float, out_s: float,
                    label: str = "", track: int = 0) -> Shot:
        """Dopisuje ujęcie na końcu ścieżki (ripple, bez luk)."""
        end = max((s.end_s for s in self.timeline.shots
                   if s.track == track), default=0.0)
        shot = Shot(source, end, in_s, out_s, label, track)
        self.timeline.add(shot)
        return shot

    def trim(self, index: int, head_s: float = 0.0,
             tail_s: float = 0.0) -> Shot:
        """Przycina ujęcie z głowy/ogona, przesuwając resztę ścieżki."""
        shot = self.timeline.shots[index]
        if head_s < 0 or tail_s < 0:
            raise ValueError("przycięcie nie może być ujemne")
        if head_s + tail_s >= shot.duration_s:
            raise ValueError("przycięcie zjada całe ujęcie")
        delta = head_s + tail_s
        shot.in_s += head_s
        shot.out_s -= tail_s
        for other in self.timeline.shots:
            if (other is not shot and other.track == shot.track
                    and other.start_s > shot.start_s):
                other.start_s = round(other.start_s - delta, 6)
        return shot

    def remove_ripple(self, index: int) -> Shot:
        """Usuwa ujęcie i domyka lukę na jego ścieżce."""
        shot = self.timeline.shots.pop(index)
        for other in self.timeline.shots:
            if (other.track == shot.track
                    and other.start_s >= shot.end_s - 1e-9):
                other.start_s = round(other.start_s - shot.duration_s, 6)
        return shot

    def add_cue(self, start_s: float, end_s: float, text: str) -> Cue:
        cue = Cue(start_s, end_s, text)
        errors = validate_cues(self.cues + [cue])
        if errors:
            raise ValueError("; ".join(errors))
        self.cues.append(cue)
        return cue

    def validate(self) -> list[str]:
        errors = self.timeline.validate() + validate_cues(self.cues)
        for cue in self.cues:
            if cue.end_s > self.timeline.duration_s + 1e-9:
                errors.append(
                    f"napis {cue.start_s}: poza końcem osi czasu")
        return errors

    def to_json(self) -> str:
        payload = {
            "title": self.timeline.title,
            "fps": self.timeline.fps,
            "duration_s": self.timeline.duration_s,
            "shots": [
                {"source": s.source, "start_s": s.start_s,
                 "in_s": s.in_s, "out_s": s.out_s, "label": s.label,
                 "track": s.track}
                for s in sorted(self.timeline.shots,
                                key=lambda s: (s.track, s.start_s))],
            "cues": [
                {"start_s": c.start_s, "end_s": c.end_s, "text": c.text}
                for c in sorted(self.cues, key=lambda c: c.start_s)],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    @classmethod
    def from_json(cls, raw: str) -> "VideoPipeline":
        data = json.loads(raw)
        timeline = VideoTimeline(title=data["title"],
                                 fps=data.get("fps", 25.0))
        for s in data.get("shots", []):
            timeline.add(Shot(s["source"], s["start_s"], s["in_s"],
                              s["out_s"], s.get("label", ""),
                              s.get("track", 0)))
        pipe = cls(timeline=timeline,
                   cues=[Cue(c["start_s"], c["end_s"], c["text"])
                         for c in data.get("cues", [])])
        errors = pipe.validate()
        if errors:
            raise ValueError("; ".join(errors))
        return pipe

    def export_bundle(self) -> dict[str, str]:
        """Pakiet dla adaptera studia: EDL + JSON + SRT (fail-closed)."""
        errors = self.validate()
        if errors:
            raise ValueError("; ".join(errors))
        stem = re.sub(r"[^A-Za-z0-9_-]+", "_",
                      self.timeline.title).strip("_") or "montaz"
        return {
            f"{stem}.edl": self.timeline.to_edl(),
            f"{stem}.json": self.to_json(),
            f"{stem}.srt": cues_to_srt(self.cues),
        }
