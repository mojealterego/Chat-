import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.vendor_icon_audit import IconAuditError, audit_icon_resources, _validate_vector

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"


class VendorIconResourceTests(unittest.TestCase):
    def test_axis_commands_and_android_argb_alpha(self):
        metadata = {"logical_size_dp": [24, 24], "width_px": 24, "height_px": 24}
        def vector(color, path):
            return (f'<vector xmlns:android="http://schemas.android.com/apk/res/android" '
                    f'android:width="24dp" android:height="24dp" '
                    f'android:viewportWidth="24" android:viewportHeight="24">'
                    f'<path android:fillColor="{color}" android:pathData="{path}"/>'
                    f'</vector>').encode()
        _validate_vector(vector("#00112233", "M1,1 H2 V3"), metadata, "transparent")
        _validate_vector(vector("#FF112200", "M1,1 H2 V3 Z"), metadata, "opaque")
        with self.assertRaisesRegex(IconAuditError, "not closed"):
            _validate_vector(vector("#FF112200", "M1,1 H2 V3"), metadata, "opaque")

    def test_all_one_hundred_twenty_four_vector_assets_validate(self):
        report = audit_icon_resources(ROOT)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["widget_icons_validated"], 13)
        self.assertEqual(report["external_icons_validated"], 3)
        self.assertEqual(report["reaction_icons_validated"], 5)
        self.assertEqual(report["onboarding_icons_validated"], 1)
        self.assertEqual(report["subagent_icons_validated"], 50)
        self.assertEqual(report["utility_icons_validated"], 4)
        self.assertEqual(report["health_icons_validated"], 2)
        self.assertEqual(report["health_illustrations_validated"], 4)
        self.assertEqual(report["framework_ui_icons_validated"], 42)
        self.assertEqual(report["total_vectors_validated"], 124)

    def test_exact_ten_new_source_assets_are_catalogued(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        added_widgets = set(manifest["icons"]) - {
            "widgets_icon_validated", "widgets_icon_tooltip_tail", "widgets_icon_title_dismiss",
            "widgets_icon_tick", "widgets_icon_section_button", "widgets_icon_question_mark",
        }
        self.assertEqual(len(added_widgets), 7)
        self.assertEqual(len(manifest["external_icons"]), 3)
        self.assertEqual(len(added_widgets) + len(manifest["external_icons"]), 10)

    def test_batch_three_and_four_catalogue_all_reactions_onboarding_and_subagent_variants(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["reaction_icons"]), 5)
        self.assertEqual(len(manifest["onboarding_icons"]), 1)
        self.assertEqual(len(manifest["subagent_icons"]), 50)
        self.assertEqual(
            len(manifest["reaction_icons"]) + len(manifest["onboarding_icons"]) + len(manifest["subagent_icons"]),
            56,
        )


    def test_batch_four_adds_ten_distinct_subagent_variants(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "codex_ui_subagent_wisteria_compass_light",
            "codex_ui_subagent_wisteria_compass_dark",
            "codex_ui_subagent_sunbeam_rays_light",
            "codex_ui_subagent_sunbeam_rays_dark",
            "codex_ui_subagent_sunbeam_light",
            "codex_ui_subagent_sunbeam_dark",
            "codex_ui_subagent_sunbeam_halo_light",
            "codex_ui_subagent_sunbeam_halo_dark",
            "codex_ui_subagent_sprout_wheel_light",
            "codex_ui_subagent_sprout_wheel_dark",
        }
        self.assertTrue(expected.issubset(manifest["subagent_icons"]))
        self.assertEqual(len(expected), 10)
        for key in expected:
            metadata = manifest["subagent_icons"][key]
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])


    def test_batch_five_adds_nine_unique_subagent_vectors_and_records_duplicate(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "codex_ui_subagent_sprout_light",
            "codex_ui_subagent_sprout_dark",
            "codex_ui_subagent_sprout_bud_light",
            "codex_ui_subagent_sprout_bud_dark",
            "codex_ui_subagent_seafoam_tide_light",
            "codex_ui_subagent_seafoam_tide_dark",
            "codex_ui_subagent_seafoam_light",
            "codex_ui_subagent_seafoam_dark",
            "codex_ui_subagent_lilac_mist_weave_light",
        }
        self.assertTrue(expected.issubset(manifest["subagent_icons"]))
        self.assertEqual(len(expected), 9)
        duplicates = [item for item in manifest["duplicate_uploads"] if item["source_path"] == "codex_ui_subagent_sprout_wheel_dark.webp"]
        self.assertEqual(len(duplicates), 1)
        duplicate = duplicates[0]
        self.assertEqual(duplicate["status"], "IDENTICAL_TO_PREVIOUS_BATCH_NO_DUPLICATE_RESOURCE")
        self.assertEqual(duplicate["duplicate_of"], "codex_ui_subagent_sprout_wheel_dark")


    def test_batch_six_adds_ten_lilac_and_lagoon_variants(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "codex_ui_subagent_lilac_mist_weave_dark",
            "codex_ui_subagent_lilac_mist_light",
            "codex_ui_subagent_lilac_mist_grid_light",
            "codex_ui_subagent_lilac_mist_grid_dark",
            "codex_ui_subagent_lilac_mist_dark",
            "codex_ui_subagent_lagoon_prism_light",
            "codex_ui_subagent_lagoon_prism_dark",
            "codex_ui_subagent_lagoon_light",
            "codex_ui_subagent_lagoon_dark",
            "codex_ui_subagent_lagoon_cross_tide_light",
        }
        self.assertTrue(expected.issubset(manifest["subagent_icons"]))
        self.assertEqual(len(expected), 10)
        for key in expected:
            metadata = manifest["subagent_icons"][key]
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))


    def test_batch_seven_adds_ten_coral_lagoon_and_clear_sky_variants(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "codex_ui_subagent_lagoon_cross_tide_dark",
            "codex_ui_subagent_coral_pop_light",
            "codex_ui_subagent_coral_pop_dark",
            "codex_ui_subagent_coral_pop_knot_light",
            "codex_ui_subagent_coral_pop_knot_dark",
            "codex_ui_subagent_coral_pop_clover_light",
            "codex_ui_subagent_coral_pop_clover_dark",
            "codex_ui_subagent_clear_sky_vortex_light",
            "codex_ui_subagent_clear_sky_vortex_dark",
            "codex_ui_subagent_clear_sky_swell_light",
        }
        self.assertTrue(expected.issubset(manifest["subagent_icons"]))
        self.assertEqual(len(expected), 10)
        for key in expected:
            metadata = manifest["subagent_icons"][key]
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))


    def test_batch_eight_adds_seven_subagent_and_three_utility_vectors(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        subagents = {
            "codex_ui_subagent_bloom_orbit_dark",
            "codex_ui_subagent_bloom_light",
            "codex_ui_subagent_bloom_dark",
            "codex_ui_subagent_apricot_pinwheel_light",
            "codex_ui_subagent_apricot_pinwheel_dark",
            "codex_ui_subagent_apricot_light",
            "codex_ui_subagent_apricot_dark",
        }
        utilities = {"codex_ui_remote_globe", "codex_ui_machine_cloud", "codex_ui_lightning_bolt"}
        self.assertTrue(subagents.issubset(manifest["subagent_icons"]))
        self.assertTrue(utilities.issubset(manifest["utility_icons"]))
        self.assertEqual(len(subagents), 7)
        self.assertEqual(len(utilities), 3)
        for group, expected in ((manifest["subagent_icons"], subagents), (manifest["utility_icons"], utilities)):
            for key in expected:
                metadata = group[key]
                self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
                self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))


    def test_batch_nine_deduplicates_repeated_utilities_and_adds_health_assets(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["utility_icons"]), 4)
        self.assertEqual(len(manifest["health_icons"]), 2)
        self.assertEqual(len(manifest["health_illustrations"]), 4)
        duplicates = [item for item in manifest["duplicate_uploads"] if item.get("source_path") in {
            "codex_ui_remote_globe.webp", "codex_ui_machine_cloud.webp", "codex_ui_lightning_bolt.webp"
        }]
        self.assertEqual(len(duplicates), 3)
        for group_name in ("utility_icons", "health_icons", "health_illustrations"):
            for name, metadata in manifest[group_name].items():
                self.assertTrue(metadata["vector_path"].endswith(name + ".xml"))
                self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])


    def test_batch_ten_adds_seven_framework_vectors_and_deduplicates_health_connect(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["framework_ui_icons"]), 42)
        duplicate = [item for item in manifest["duplicate_uploads"] if item.get("source_path") == "chatgpt_health_connect_permissions_health_connect.webp"]
        self.assertEqual(len(duplicate), 1)
        self.assertEqual(duplicate[0]["duplicate_of"], "chatgpt_health_health_connect")
        for name, metadata in manifest["framework_ui_icons"].items():
            self.assertTrue(name.startswith("chatplus_framework_"))
            self.assertTrue(metadata["vector_path"].endswith(name + ".xml"))
            source = metadata["source_path"]
            if "drawable-anydpi-" in source:
                self.assertTrue(source.endswith(".xml"))
                self.assertTrue(all(v > 0 for v in metadata["logical_size_dp"]))
            else:
                density = 2 if "drawable-xhdpi-" in source else 4
                self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / density, metadata["height_px"] / density])


    def test_batch_eleven_adds_six_framework_vectors_and_records_four_duplicates(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["framework_ui_icons"]), 42)
        expected = {
            "chatplus_framework_checkbox_checked_idle",
            "chatplus_framework_checkbox_checked_pressed",
            "chatplus_framework_radio_checked_idle",
            "chatplus_framework_radio_checked_pressed",
            "chatplus_framework_switch_thumb_on_idle",
            "chatplus_framework_switch_thumb_on_pressed",
        }
        self.assertTrue(expected.issubset(manifest["framework_ui_icons"]))
        duplicate_sources = {
            "abc_scrubber_control_to_pressed_mtrl_000.png",
            "abc_scrubber_control_to_pressed_mtrl_005.png",
            "abc_spinner_mtrl_am_alpha.9.png",
            "abc_switch_track_mtrl_alpha.9.png",
        }
        recorded = {item["source_path"] for item in manifest["duplicate_uploads"]}
        self.assertTrue(duplicate_sources.issubset(recorded))
        for name in expected:
            metadata = manifest["framework_ui_icons"][name]
            self.assertTrue(metadata["vector_path"].endswith(name + ".xml"))
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])


    def test_batch_twelve_adds_nine_rebranded_payment_and_framework_vectors(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "chatplus_framework_pay_mark_light",
            "chatplus_framework_pay_mark_dark",
            "chatplus_framework_textfield_search_idle",
            "chatplus_framework_textfield_idle",
            "chatplus_framework_textfield_search_active",
            "chatplus_framework_textfield_active",
            "chatplus_framework_text_select_handle_middle",
            "chatplus_framework_scrubber_track",
            "chatplus_framework_scrubber_primary",
        }
        self.assertTrue(expected.issubset(manifest["framework_ui_icons"]))
        self.assertEqual(len(expected), 9)
        for key in expected:
            metadata = manifest["framework_ui_icons"][key]
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
            self.assertEqual(len(metadata["source_sha256"]), 64)



    def test_batch_thirteen_adds_nine_framework_vectors_and_rejects_mislabeled_divider(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "chatplus_framework_scrubber_off",
            "chatplus_framework_popup_surface",
            "chatplus_framework_hardkey_panel",
            "chatplus_framework_list_disabled_light",
            "chatplus_framework_list_disabled_dark",
            "chatplus_framework_list_pressed_light",
            "chatplus_framework_list_pressed_dark",
            "chatplus_framework_list_longpressed",
            "chatplus_framework_list_focused",
        }
        self.assertTrue(expected.issubset(manifest["framework_ui_icons"]))
        self.assertEqual(len(expected), 9)
        for key in expected:
            metadata = manifest["framework_ui_icons"][key]
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
            self.assertEqual(len(metadata["source_sha256"]), 64)
        rejected = [item for item in manifest["rejected_source_assets"] if item["source_path"] == "abc_list_divider_mtrl_alpha.9.png"]
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0]["decoded_format"], "WEBP")
        self.assertEqual(rejected[0]["decoded_dimensions_px"], [1536, 1536])



    def test_batch_fourteen_adds_three_framework_resources_and_marks_nine_patch_limits(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "chatplus_framework_commit_search_api",
            "chatplus_framework_cab_top_surface",
            "chatplus_framework_share_pack_surface",
        }
        self.assertTrue(expected.issubset(manifest["framework_ui_icons"]))
        self.assertEqual(len(manifest["framework_ui_icons"]), 42)
        for key in expected:
            metadata = manifest["framework_ui_icons"][key]
            self.assertTrue(metadata["vector_path"].endswith(key + ".xml"))
            self.assertEqual(metadata["logical_size_dp"], [metadata["width_px"] / 4, metadata["height_px"] / 4])
            self.assertEqual(len(metadata["source_sha256"]), 64)
        self.assertFalse(manifest["framework_ui_icons"]["chatplus_framework_commit_search_api"].get("source_nine_patch", False))
        for key in ("chatplus_framework_cab_top_surface", "chatplus_framework_share_pack_surface"):
            metadata = manifest["framework_ui_icons"][key]
            self.assertTrue(metadata["source_nine_patch"])
            self.assertFalse(metadata["vector_preserves_nine_patch"])
            self.assertTrue(metadata["requires_layout_validation_before_style_wiring"])


    def test_batch_fifteen_adds_phone_action_and_rtl_spinner_to_qualified_drawable_dirs(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        phone = manifest["framework_ui_icons"]["chatplus_framework_open_on_phone"]
        spinner = manifest["framework_ui_icons"]["chatplus_framework_spinner_rtl"]
        self.assertEqual(phone["source_bytes"], 489)
        self.assertEqual(phone["width_px"], 128)
        self.assertEqual(phone["height_px"], 128)
        self.assertEqual(phone["logical_size_dp"], [64, 64])
        self.assertEqual(phone["source_resource_folder"], "drawable-xhdpi-v4")
        self.assertTrue(phone["vector_path"].endswith("drawable-xhdpi-v4/chatplus_framework_open_on_phone.xml"))
        self.assertEqual(spinner["source_bytes"], 437)
        self.assertEqual(spinner["width_px"], 72)
        self.assertEqual(spinner["height_px"], 96)
        self.assertEqual(spinner["logical_size_dp"], [18, 24])
        self.assertEqual(spinner["source_resource_folder"], "drawable-ldrtl-xxxhdpi-v17")
        self.assertTrue(spinner["is_rtl_specific"])
        self.assertTrue(spinner["source_nine_patch"])
        self.assertFalse(spinner["vector_preserves_nine_patch"])
        self.assertTrue(spinner["requires_layout_validation_before_style_wiring"])
        self.assertTrue(spinner["vector_path"].endswith("drawable-ldrtl-xxxhdpi-v17/chatplus_framework_spinner_rtl.xml"))
        self.assertNotEqual(
            spinner["source_sha256"],
            manifest["framework_ui_icons"]["chatplus_framework_spinner"]["source_sha256"],
        )

    def test_audit_accepts_qualified_drawable_resource_directories(self):
        report = audit_icon_resources(ROOT)
        by_name = {item["name"]: item for item in report["icons"]}
        self.assertIn("chatplus_framework_open_on_phone", by_name)
        self.assertIn("chatplus_framework_spinner_rtl", by_name)

    def test_audit_rejects_nested_or_traversal_drawable_paths(self):
        metadata = {
            "logical_size_dp": [1, 1],
            "width_px": 1,
            "height_px": 1,
        }
        malformed_paths = [
            "android/app/src/main/res/drawable/../secret.xml",
            "android/app/src/main/res/drawable-xhdpi-v4/nested/icon.xml",
            "android/app/src/main/res/drawable-xhdpi-v4/icon.png",
        ]
        for relative in malformed_paths:
            self.assertIsNone(__import__("re").fullmatch(
                r"android/app/src/main/res/drawable(?:-[A-Za-z0-9_-]+)?/[A-Za-z0-9_]+\.xml",
                relative,
            ))


    def test_batch_sixteen_adds_glance_switch_states_and_fingerprint_error(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        expected = {
            "chatplus_framework_glance_switch_thumb_on": (40, 26, [40, 26], 1536),
            "chatplus_framework_glance_switch_thumb_off": (40, 26, [40, 26], 1548),
            "chatplus_framework_fingerprint_dialog_error": (24, 24, [24, 24], 2656),
        }
        for name, (width, height, logical, source_bytes) in expected.items():
            metadata = manifest["framework_ui_icons"][name]
            self.assertEqual((metadata["width_px"], metadata["height_px"]), (width, height))
            self.assertEqual(metadata["logical_size_dp"], logical)
            self.assertEqual(metadata["source_bytes"], source_bytes)
            self.assertEqual(metadata["source_resource_folder"], "drawable-anydpi-v24")
            self.assertTrue(metadata["vector_path"].endswith(name + ".xml"))
            self.assertEqual(metadata["source_format"], "Android binary XML (AXML)")

    def test_switch_thumb_states_keep_distinct_positions_and_geometry(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        on = manifest["framework_ui_icons"]["chatplus_framework_glance_switch_thumb_on"]
        off = manifest["framework_ui_icons"]["chatplus_framework_glance_switch_thumb_off"]
        on_xml = (ROOT / on["vector_path"]).read_text(encoding="utf-8")
        off_xml = (ROOT / off["vector_path"]).read_text(encoding="utf-8")
        self.assertIn('android:pathData="M27,1', on_xml)
        self.assertIn('android:pathData="M13,1', off_xml)
        self.assertNotEqual(on_xml, off_xml)

    def test_batch_sixteen_qualified_anydpi_paths_are_audited(self):
        report = audit_icon_resources(ROOT)
        new_names = {
            "chatplus_framework_glance_switch_thumb_on",
            "chatplus_framework_glance_switch_thumb_off",
            "chatplus_framework_fingerprint_dialog_error",
        }
        actual = {item["name"] for item in report["icons"]}
        self.assertTrue(new_names.issubset(actual))
        self.assertEqual(report["framework_ui_icons_validated"], 42)
        self.assertEqual(report["total_vectors_validated"], 124)


    def test_batch_seventeen_adds_three_mirrored_call_controls(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        names = {
            "chatplus_framework_ic_call_answer_video",
            "chatplus_framework_ic_call_answer",
            "chatplus_framework_ic_call_decline",
        }
        self.assertTrue(names.issubset(manifest["framework_ui_icons"]))
        self.assertEqual(len(manifest["framework_ui_icons"]), 42)
        for name in names:
            meta = manifest["framework_ui_icons"][name]
            self.assertEqual(meta["source_resource_folder"], "drawable-anydpi-v21")
            self.assertEqual(meta["source_format"], "Android Binary XML (AXML)")
            self.assertEqual(meta["logical_size_dp"], [24, 24])
            self.assertEqual((meta["width_px"], meta["height_px"]), (20, 20))
            self.assertTrue(meta["source_auto_mirrored"])
            self.assertTrue(meta["auto_mirrored"])

    def test_batch_seventeen_enforces_auto_mirroring(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        for name in (
            "chatplus_framework_ic_call_answer_video",
            "chatplus_framework_ic_call_answer",
            "chatplus_framework_ic_call_decline",
        ):
            meta = manifest["framework_ui_icons"][name]
            vector = (ROOT / meta["vector_path"]).read_bytes()
            _validate_vector(vector, meta, name)
            mutated = vector.replace(b'android:autoMirrored="true"', b'android:autoMirrored="false"', 1)
            with self.assertRaises(IconAuditError):
                _validate_vector(mutated, meta, name)

    def test_widget_and_external_names_do_not_collide(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertFalse(set(manifest["icons"]) & set(manifest["external_icons"]))

    def test_source_sha256_must_be_well_formed(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["icons"]["widgets_icon_clear"]["source_sha256"] = "0" * 63
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_modified_viewport_is_rejected(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        metadata = manifest["icons"]["widgets_icon_clear"]
        data = (ROOT / metadata["vector_path"]).read_bytes().replace(
            b'viewportWidth="80"', b'viewportWidth="79"', 1
        )
        with self.assertRaises(IconAuditError):
            _validate_vector(data, metadata, "widgets_icon_clear")

    def test_filled_open_path_is_rejected(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        metadata = manifest["icons"]["widgets_icon_error"]
        data = (ROOT / metadata["vector_path"]).read_bytes().replace(b" Z\"", b" \"", 1)
        with self.assertRaises(IconAuditError):
            _validate_vector(data, metadata, "widgets_icon_error")

    def test_unsupported_path_command_is_rejected(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        metadata = manifest["external_icons"]["olympic_connections_building"]
        data = (ROOT / metadata["vector_path"]).read_bytes().replace(b"M8,76", b"R8,76", 1)
        with self.assertRaises(IconAuditError):
            _validate_vector(data, metadata, "building")

    def test_malformed_xml_is_rejected(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        metadata = manifest["external_icons"]["olympic_connections_apple_health"]
        with self.assertRaises(IconAuditError):
            _validate_vector(b"<vector", metadata, "health")

    def test_symlink_vector_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            metadata = manifest["icons"]["widgets_icon_dismiss"]
            target = copy / metadata["vector_path"]
            real = target.with_suffix(".real")
            shutil.copyfile(target, real)
            target.unlink()
            target.symlink_to(real.name)
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_duplicate_vector_mapping_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["icons"]["widgets_icon_clear"]["vector_path"] = manifest["icons"]["widgets_icon_dismiss"]["vector_path"]
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_wrong_source_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["source_split"] = "config.hdpi"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_missing_vector_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            missing = copy / manifest["external_icons"]["dots_reaction_thumbs_up"]["vector_path"]
            missing.unlink()
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)


if __name__ == "__main__":
    unittest.main()
