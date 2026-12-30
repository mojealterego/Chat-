"""Punkt 10 Game Buildera: adaptery opcjonalne jako kontrakty.

Kod własny, czysty stdlib, 0 zł. Żaden adapter nie zakłada konta,
nie kupuje niczego i nie przechowuje poświadczeń: eksport
Unity/Unreal i Cloud Forge działają wyłącznie BYOL/BYOK na koncie
twórcy, monetyzacja wymaga confirmOverUsd i zgód UMP, Audio2Face
wymaga zgody głosowej, LiteRT wymaga testu na urządzeniu.
Każdy kontrakt zwraca plan albo listę blokad (fail-closed).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Plan:
    adapter: str
    steps: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    blocks: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.blocks


# --- eksport silników BYOL -------------------------------------------

@dataclass
class EngineExportRequest:
    engine: str                  # "unity" | "unreal"
    own_account: bool = False    # konto twórcy (BYOL)
    license_attested: bool = False
    project_ir_valid: bool = False
    expected_revenue_usd: float = 0.0


def engine_export_plan(req: EngineExportRequest) -> Plan:
    plan = Plan(adapter=f"export-{req.engine}")
    if req.engine not in ("unity", "unreal"):
        plan.blocks.append(f"nieznany silnik: {req.engine}")
        return plan
    if not req.project_ir_valid:
        plan.blocks.append("JSON IR nie przeszedł walidatora — eksport wstrzymany")
    if not req.own_account:
        plan.blocks.append("BYOL: wymagane własne konto twórcy w silniku; "
                           "Chat+ nie zakłada kont")
    if not req.license_attested:
        plan.blocks.append("wymagane potwierdzenie licencji silnika przez twórcę")
    if plan.blocks:
        return plan
    if req.engine == "unreal":
        plan.warnings.append(
            "Unreal: royalty 5% od przychodu produktu powyżej 1 mln USD "
            "(do weryfikacji w aktualnym EULA przed publikacją)")
    else:
        plan.warnings.append(
            "Unity: plan Personal ma próg przychodu — zweryfikować "
            "aktualne warunki przed publikacją")
    plan.steps = [
        "wygenerować projekt silnika z JSON IR (placeholder-first)",
        "kompilacja na koncie/maszynie twórcy (BYOL)",
        "artefakt wraca do .oxg z provenance i oznaczeniem AI",
    ]
    return plan


# --- Cloud Forge BYOL -------------------------------------------------

@dataclass
class CloudForgeRequest:
    own_ci_account: bool = False     # np. własne repo/CI twórcy
    secrets_in_own_vault: bool = False
    project_ir_valid: bool = False


def cloud_forge_plan(req: CloudForgeRequest) -> Plan:
    plan = Plan(adapter="cloud-forge-byol")
    if not req.project_ir_valid:
        plan.blocks.append("JSON IR nie przeszedł walidatora")
    if not req.own_ci_account:
        plan.blocks.append("BYOL: kompilacja tylko na koncie CI twórcy")
    if not req.secrets_in_own_vault:
        plan.blocks.append("sekrety wyłącznie w sejfie twórcy; "
                           "Chat+ ich nie przechowuje ani nie widzi")
    if plan.blocks:
        return plan
    plan.steps = [
        "eksport projektu (Godot/silnik BYOL) do repo twórcy",
        "build w CI twórcy, podpis kluczem twórcy",
        "pobranie artefaktu i weryfikacja SHA-256 manifestu .oxg",
    ]
    return plan


# --- monetyzacja: confirmOverUsd + UMP --------------------------------

@dataclass
class MonetizationRequest:
    estimated_cost_usd: float = 0.0
    confirm_over_usd: float | None = None   # próg potwierdzenia twórcy
    user_confirmed: bool = False
    ump_consent: bool = False               # zgoda UMP (reklamy, EOG)
    ads_enabled: bool = False
    own_ad_account: bool = False


def monetization_plan(req: MonetizationRequest) -> Plan:
    plan = Plan(adapter="monetization")
    if req.confirm_over_usd is None:
        plan.blocks.append("brak progu confirmOverUsd — kosztowne operacje "
                           "wymagają jawnego limitu twórcy")
    elif req.estimated_cost_usd > req.confirm_over_usd and not req.user_confirmed:
        plan.blocks.append(
            f"koszt {req.estimated_cost_usd:.2f} USD przekracza próg "
            f"confirmOverUsd {req.confirm_over_usd:.2f} USD — "
            "wymagane potwierdzenie twórcy")
    if req.ads_enabled:
        if not req.ump_consent:
            plan.blocks.append("reklamy wymagają zgody UMP przed inicjalizacją SDK")
        if not req.own_ad_account:
            plan.blocks.append("konto reklamowe twórcy (BYOK); brak konta = reklamy wyłączone")
    if plan.blocks:
        return plan
    plan.steps = ["operacja w limicie confirmOverUsd albo potwierdzona",
                  "rozliczenie poza Chat+ (konto twórcy)"]
    if req.ads_enabled:
        plan.steps.append("inicjalizacja SDK reklam dopiero po zgodzie UMP")
    return plan


# --- Audio2Face (opcjonalny, poza urządzeniem) ------------------------

@dataclass
class Audio2FaceRequest:
    voice_consent: bool = False       # zgoda na głos/twarz (rejestr zgód, pkt 8)
    own_gpu_or_cloud: bool = False    # BYOL: sprzęt/konto twórcy
    commercial_use: bool = False


def audio2face_plan(req: Audio2FaceRequest) -> Plan:
    plan = Plan(adapter="audio2face")
    if not req.voice_consent:
        plan.blocks.append("brak zgody głosowej — synteza twarzy/głosu zablokowana")
    if not req.own_gpu_or_cloud:
        plan.blocks.append("BYOL: Audio2Face poza telefonem, na sprzęcie/koncie twórcy")
    if plan.blocks:
        return plan
    plan.warnings.append("zweryfikować licencję modelu Audio2Face "
                         "dla planowanego użycia przed publikacją")
    plan.steps = ["eksport kwestii dialogowych z JSON IR",
                  "generowanie blendshape'ów poza urządzeniem",
                  "import animacji do projektu z provenance"]
    return plan


# --- LiteRT (opcjonalny akcelerator NPU) ------------------------------

@dataclass
class LiteRtRequest:
    device_tested: bool = False
    model_license_verified: bool = False
    fallback_llama_cpp: bool = True   # baza: llama.cpp CPU (pkt 3)


def litert_plan(req: LiteRtRequest) -> Plan:
    plan = Plan(adapter="litert")
    if not req.model_license_verified:
        plan.blocks.append("licencja wag modelu niezweryfikowana")
    if not req.device_tested:
        plan.blocks.append("LiteRT/NPU tylko po teście na urządzeniu "
                           "(kolizje bibliotek dispatch, różnice SoC)")
    if not req.fallback_llama_cpp:
        plan.blocks.append("wymagany fallback llama.cpp CPU — LiteRT jest "
                           "akceleratorem opcjonalnym, nie bazą")
    if plan.blocks:
        return plan
    plan.steps = ["włączyć LiteRT jako akcelerator dla przetestowanego urządzenia",
                  "pomiar Perfetto/termiczny przed wydaniem"]
    return plan


ADAPTERS = {
    "export-unity": engine_export_plan,
    "export-unreal": engine_export_plan,
    "cloud-forge-byol": cloud_forge_plan,
    "monetization": monetization_plan,
    "audio2face": audio2face_plan,
    "litert": litert_plan,
}
