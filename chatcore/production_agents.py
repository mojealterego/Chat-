"""Deterministyczny kontrakt orkiestracji produkcji filmu i gry.

Moduł nie generuje mediów. Buduje i waliduje plan pracy agentów, pilnuje
zależności, limitów klipów/czasu filmu oraz bramek akceptacji. Wykonawcy
LLM, renderery i silniki są później podpinane jako narzędzia AgentRuntime.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ProductionKind(str, Enum):
    CINEMA = "cinema"
    GAME = "game"


class JobStatus(str, Enum):
    PENDING = "PENDING"
    BLOCKED = "BLOCKED"
    READY = "READY"
    RUNNING = "RUNNING"
    REVIEW = "REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DONE = "DONE"


@dataclass(frozen=True)
class AgentRole:
    role_id: str
    name_pl: str
    kind: ProductionKind
    stage: str
    produces: tuple[str, ...]
    depends_on: tuple[str, ...] = ()
    human_gate: bool = False


@dataclass
class ProductionJob:
    job_id: str
    role_id: str
    status: JobStatus = JobStatus.PENDING
    artifact_ids: list[str] = field(default_factory=list)
    error: str = ""


@dataclass
class ProductionPlan:
    project_id: str
    kind: ProductionKind
    title: str
    duration_seconds: int = 0
    clip_limit_seconds: int = 30
    jobs: list[ProductionJob] = field(default_factory=list)
    approved_gates: set[str] = field(default_factory=set)


def _cinema_roles() -> tuple[AgentRole, ...]:
    return (
        AgentRole("showrunner", "Showrunner", ProductionKind.CINEMA, "planning", ("project-bible",)),
        AgentRole("screenwriter", "Scenarzysta", ProductionKind.CINEMA, "story", ("script",), ("showrunner",)),
        AgentRole("storyboard", "Storyboard", ProductionKind.CINEMA, "preproduction", ("shot-list",), ("screenwriter",)),
        AgentRole("character", "Character Director", ProductionKind.CINEMA, "preproduction", ("character-bible",), ("showrunner",)),
        AgentRole("location", "Location Designer", ProductionKind.CINEMA, "preproduction", ("location-bible",), ("showrunner",)),
        AgentRole("cinematography", "Cinematographer", ProductionKind.CINEMA, "preproduction", ("camera-plan",), ("storyboard",)),
        AgentRole("avatar_video", "Avatar/Video Director", ProductionKind.CINEMA, "generation", ("video-clips",), ("character", "location", "cinematography"), True),
        AgentRole("animation", "Animation Director", ProductionKind.CINEMA, "generation", ("animation-review",), ("avatar_video",)),
        AgentRole("voice", "Voice Director", ProductionKind.CINEMA, "audio", ("voice-takes",), ("screenwriter", "character"), True),
        AgentRole("sound", "Sound Designer", ProductionKind.CINEMA, "audio", ("sound-pack",), ("voice",)),
        AgentRole("editor", "Editor", ProductionKind.CINEMA, "postproduction", ("timeline",), ("avatar_video", "sound"), True),
        AgentRole("vfx", "VFX/Compositing", ProductionKind.CINEMA, "postproduction", ("composite",), ("editor",)),
        AgentRole("colorist", "Colorist", ProductionKind.CINEMA, "postproduction", ("graded-timeline",), ("vfx",)),
        AgentRole("continuity", "Continuity Supervisor", ProductionKind.CINEMA, "qa", ("continuity-report",), ("editor", "character")),
        AgentRole("localization", "Localization Director", ProductionKind.CINEMA, "delivery", ("localized-timeline",), ("continuity", "voice")),
        AgentRole("cinema_qa", "Cinema QA", ProductionKind.CINEMA, "qa", ("release-report",), ("colorist", "localization"), True),
        AgentRole("cinema_release", "Cinema Release Manager", ProductionKind.CINEMA, "delivery", ("film-package",), ("cinema_qa",), True),
    )


def _game_roles() -> tuple[AgentRole, ...]:
    return (
        AgentRole("game_director", "Game Director", ProductionKind.GAME, "planning", ("game-bible",)),
        AgentRole("narrative", "Narrative Director", ProductionKind.GAME, "story", ("narrative-graph",), ("game_director",)),
        AgentRole("systems", "Systems Designer", ProductionKind.GAME, "design", ("systems-spec",), ("game_director",)),
        AgentRole("level", "Level Designer", ProductionKind.GAME, "design", ("level-layout",), ("narrative", "systems")),
        AgentRole("character_game", "Character Designer", ProductionKind.GAME, "art", ("character-assets",), ("game_director",)),
        AgentRole("world", "World Builder", ProductionKind.GAME, "art", ("world-assets",), ("level",)),
        AgentRole("npc_ai", "NPC AI Designer", ProductionKind.GAME, "systems", ("npc-behavior",), ("systems", "character_game")),
        AgentRole("gameplay", "Gameplay Programmer", ProductionKind.GAME, "implementation", ("gameplay-build",), ("systems", "level")),
        AgentRole("engine", "Engine Adapter", ProductionKind.GAME, "implementation", ("engine-project",), ("gameplay",)),
        AgentRole("technical_art", "Technical Artist", ProductionKind.GAME, "implementation", ("optimized-assets",), ("world", "engine")),
        AgentRole("game_audio", "Game Audio Director", ProductionKind.GAME, "audio", ("game-audio",), ("level",)),
        AgentRole("uiux", "UI/UX Designer", ProductionKind.GAME, "ux", ("ui-build",), ("game_director",)),
        AgentRole("playtest", "Playtest Agent", ProductionKind.GAME, "qa", ("playtest-report",), ("engine", "uiux", "game_audio")),
        AgentRole("performance", "Performance Agent", ProductionKind.GAME, "qa", ("performance-report",), ("playtest",)),
        AgentRole("accessibility", "Accessibility Agent", ProductionKind.GAME, "qa", ("accessibility-report",), ("uiux", "playtest")),
        AgentRole("game_qa", "Game QA", ProductionKind.GAME, "qa", ("game-release-report",), ("performance", "accessibility"), True),
        AgentRole("game_release", "Game Release Manager", ProductionKind.GAME, "delivery", ("game-package",), ("game_qa",), True),
    )


ROLES: dict[str, AgentRole] = {
    role.role_id: role for role in (*_cinema_roles(), *_game_roles())
}


def roles_for(kind: ProductionKind) -> tuple[AgentRole, ...]:
    return tuple(role for role in ROLES.values() if role.kind is kind)


class ProductionOrchestrator:
    """Buduje plan, zwalnia zależności i egzekwuje bramki HITL."""

    def create_plan(self, project_id: str, kind: ProductionKind, title: str,
                    duration_seconds: int = 0) -> ProductionPlan:
        if not project_id or not title:
            raise ValueError("project_id i title są wymagane")
        if duration_seconds < 0 or duration_seconds > 2 * 60 * 60:
            raise ValueError("film może mieć od 0 do 7200 sekund")
        plan = ProductionPlan(project_id, kind, title, duration_seconds)
        plan.jobs = [ProductionJob(f"{project_id}:{role.role_id}", role.role_id)
                     for role in roles_for(kind)]
        self._refresh(plan)
        return plan

    def approve_gate(self, plan: ProductionPlan, gate: str) -> None:
        if gate not in {"story", "assets", "generation", "edit", "release"}:
            raise ValueError(f"nieznana bramka: {gate}")
        plan.approved_gates.add(gate)
        self._refresh(plan)

    def start(self, plan: ProductionPlan, role_id: str) -> ProductionJob:
        job = self._job(plan, role_id)
        if job.status is not JobStatus.READY:
            raise RuntimeError(f"rola {role_id} nie jest READY: {job.status.value}")
        job.status = JobStatus.RUNNING
        return job

    def submit(self, plan: ProductionPlan, role_id: str, artifact_id: str) -> ProductionJob:
        if not artifact_id or "/" in artifact_id or "\\" in artifact_id:
            raise ValueError("artifact_id musi być niepustym identyfikatorem")
        job = self._job(plan, role_id)
        if job.status is not JobStatus.RUNNING:
            raise RuntimeError(f"rola {role_id} nie jest RUNNING")
        job.artifact_ids.append(artifact_id)
        job.status = JobStatus.REVIEW
        return job

    def accept(self, plan: ProductionPlan, role_id: str) -> ProductionJob:
        job = self._job(plan, role_id)
        if job.status is not JobStatus.REVIEW or not job.artifact_ids:
            raise RuntimeError("akceptacja wymaga REVIEW i artefaktu")
        job.status = JobStatus.DONE
        self._refresh(plan)
        return job

    def _job(self, plan: ProductionPlan, role_id: str) -> ProductionJob:
        for job in plan.jobs:
            if job.role_id == role_id:
                return job
        raise KeyError(f"brak roli: {role_id}")

    def _refresh(self, plan: ProductionPlan) -> None:
        completed = {job.role_id for job in plan.jobs if job.status is JobStatus.DONE}
        for job in plan.jobs:
            if job.status not in (JobStatus.PENDING, JobStatus.BLOCKED):
                continue
            role = ROLES[job.role_id]
            if any(dep not in completed for dep in role.depends_on):
                job.status = JobStatus.BLOCKED
                job.error = "oczekuje na zależności"
                continue
            required_gate = {
                "generation": "generation",
                "postproduction": "edit",
                "delivery": "release",
            }.get(role.stage, "story")
            if role.human_gate and required_gate not in plan.approved_gates:
                job.status = JobStatus.BLOCKED
                job.error = f"wymaga bramki człowieka: {required_gate}"
                continue
            job.status = JobStatus.READY
            job.error = ""


def validate_plan(plan: ProductionPlan) -> list[str]:
    errors: list[str] = []
    roles = roles_for(plan.kind)
    ids = {role.role_id for role in roles}
    if plan.duration_seconds > 7200:
        errors.append("duration_seconds przekracza 2 godziny")
    if plan.clip_limit_seconds > 30:
        errors.append("clip_limit_seconds przekracza 30 sekund")
    for role in roles:
        errors.extend(f"{role.role_id}: brak zależności {dep}"
                      for dep in role.depends_on if dep not in ids)
    if len({job.role_id for job in plan.jobs}) != len(plan.jobs):
        errors.append("zduplikowane role w planie")
    return errors
