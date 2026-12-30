"""Moduł wideo Chat+ — kod własny (fala 3 integracji).

Kontrakt montażu: lista ujęć (EDL) jako dane. Silniki GPL
(Shotcut/Kdenlive/ffmpeg) działają wyłącznie jako narzędzia
zewnętrzne za zaporą IPC/MCP; tutaj żyje tylko model osi czasu,
walidacja i eksport listy montażowej.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Shot:
    source: str
    start_s: float          # początek na osi czasu
    in_s: float             # punkt wejścia w materiale źródłowym
    out_s: float            # punkt wyjścia w materiale źródłowym
    label: str = ""
    track: int = 0

    @property
    def duration_s(self) -> float:
        return round(self.out_s - self.in_s, 6)

    @property
    def end_s(self) -> float:
        return round(self.start_s + self.duration_s, 6)


@dataclass
class VideoTimeline:
    title: str
    shots: list[Shot] = field(default_factory=list)
    fps: float = 25.0

    def add(self, shot: Shot) -> Shot:
        self.shots.append(shot)
        return shot

    def validate(self) -> list[str]:
        errors = []
        if self.fps <= 0:
            errors.append("fps musi być > 0")
        for s in self.shots:
            if s.out_s <= s.in_s:
                errors.append(f"ujęcie {s.source}: out_s <= in_s")
            if s.start_s < 0 or s.in_s < 0:
                errors.append(f"ujęcie {s.source}: ujemny czas")
        for track in {s.track for s in self.shots}:
            ordered = sorted((s for s in self.shots if s.track == track),
                             key=lambda s: s.start_s)
            for prev, cur in zip(ordered, ordered[1:]):
                if cur.start_s < prev.end_s - 1e-9:
                    errors.append(
                        f"ścieżka {track}: nakładka {prev.source} / {cur.source}")
        return errors

    @property
    def duration_s(self) -> float:
        return max((s.end_s for s in self.shots), default=0.0)

    def gaps(self, track: int = 0) -> list[tuple[float, float]]:
        ordered = sorted((s for s in self.shots if s.track == track),
                         key=lambda s: s.start_s)
        out, cursor = [], 0.0
        for s in ordered:
            if s.start_s > cursor + 1e-9:
                out.append((cursor, s.start_s))
            cursor = max(cursor, s.end_s)
        return out

    def split(self, index: int, at_s: float) -> None:
        """Dzieli ujęcie na osi czasu w punkcie at_s (bezwzględnym)."""
        s = self.shots[index]
        if not (s.start_s < at_s < s.end_s):
            raise ValueError("punkt podziału poza ujęciem")
        offset = at_s - s.start_s
        right = Shot(s.source, at_s, s.in_s + offset, s.out_s,
                     s.label, s.track)
        s.out_s = s.in_s + offset
        self.shots.insert(index + 1, right)

    def to_edl(self) -> str:
        """Eksport listy montażowej (tekst, format własny czytelny dla
        adaptera zewnętrznego narzędzia)."""
        lines = [f"TITLE: {self.title}", f"FPS: {self.fps}"]
        ordered = sorted(self.shots, key=lambda s: (s.track, s.start_s))
        for i, s in enumerate(ordered, 1):
            lines.append(
                f"{i:03d}  track={s.track} src={s.source} "
                f"in={s.in_s:.3f} out={s.out_s:.3f} "
                f"timeline={s.start_s:.3f}-{s.end_s:.3f} label={s.label}")
        return "\n".join(lines) + "\n"
