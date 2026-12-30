import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from adapters import (  # noqa: E402
    Audio2FaceRequest, CloudForgeRequest, EngineExportRequest, LiteRtRequest,
    MonetizationRequest, audio2face_plan, cloud_forge_plan,
    engine_export_plan, litert_plan, monetization_plan)


class AdapterTests(unittest.TestCase):
    def test_engine_export_fail_closed_without_byol(self):
        plan = engine_export_plan(EngineExportRequest(engine="unreal"))
        self.assertFalse(plan.ok)
        self.assertEqual(len(plan.blocks), 3)

    def test_unreal_byol_ok_with_royalty_warning(self):
        plan = engine_export_plan(EngineExportRequest(
            engine="unreal", own_account=True, license_attested=True,
            project_ir_valid=True))
        self.assertTrue(plan.ok)
        self.assertTrue(any("5%" in w for w in plan.warnings))

    def test_unity_byol_ok(self):
        plan = engine_export_plan(EngineExportRequest(
            engine="unity", own_account=True, license_attested=True,
            project_ir_valid=True))
        self.assertTrue(plan.ok)

    def test_unknown_engine_blocked(self):
        self.assertFalse(engine_export_plan(
            EngineExportRequest(engine="cryengine")).ok)

    def test_cloud_forge_requires_own_ci_and_vault(self):
        self.assertFalse(cloud_forge_plan(CloudForgeRequest()).ok)
        self.assertTrue(cloud_forge_plan(CloudForgeRequest(
            own_ci_account=True, secrets_in_own_vault=True,
            project_ir_valid=True)).ok)

    def test_monetization_confirm_over_usd(self):
        over = monetization_plan(MonetizationRequest(
            estimated_cost_usd=5.0, confirm_over_usd=1.0))
        self.assertFalse(over.ok)
        confirmed = monetization_plan(MonetizationRequest(
            estimated_cost_usd=5.0, confirm_over_usd=1.0,
            user_confirmed=True))
        self.assertTrue(confirmed.ok)
        no_threshold = monetization_plan(MonetizationRequest(
            estimated_cost_usd=0.0))
        self.assertFalse(no_threshold.ok)

    def test_ads_require_ump_and_own_account(self):
        plan = monetization_plan(MonetizationRequest(
            confirm_over_usd=0.0, ads_enabled=True))
        self.assertFalse(plan.ok)
        self.assertEqual(len(plan.blocks), 2)
        ok = monetization_plan(MonetizationRequest(
            confirm_over_usd=0.0, ads_enabled=True, ump_consent=True,
            own_ad_account=True))
        self.assertTrue(ok.ok)

    def test_audio2face_requires_consent_and_byol(self):
        self.assertFalse(audio2face_plan(Audio2FaceRequest()).ok)
        self.assertTrue(audio2face_plan(Audio2FaceRequest(
            voice_consent=True, own_gpu_or_cloud=True)).ok)

    def test_litert_requires_device_test_and_fallback(self):
        self.assertFalse(litert_plan(LiteRtRequest(
            model_license_verified=True)).ok)
        self.assertFalse(litert_plan(LiteRtRequest(
            device_tested=True, model_license_verified=True,
            fallback_llama_cpp=False)).ok)
        self.assertTrue(litert_plan(LiteRtRequest(
            device_tested=True, model_license_verified=True)).ok)


if __name__ == "__main__":
    unittest.main()
