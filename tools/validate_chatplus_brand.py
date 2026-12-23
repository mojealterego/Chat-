#!/usr/bin/env python3
"""Validate Chat+ launcher and brand-resource wiring without Android SDK dependencies."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android/app/src/main"
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def validate() -> list[str]:
    errors: list[str] = []
    manifest = ET.parse(ANDROID / "AndroidManifest.xml").getroot()
    application = manifest.find("application")
    if application is None:
        errors.append("application element is missing")
    elif (
        application.get(ANDROID_NS + "icon") != "@mipmap/ic_launcher"
        or application.get(ANDROID_NS + "roundIcon") != "@mipmap/ic_launcher_round"
    ):
        errors.append("manifest launcher references are missing or inconsistent")

    launcher = ET.parse(ANDROID / "res/mipmap-anydpi-v26/ic_launcher.xml").getroot()
    round_icon = ET.parse(ANDROID / "res/mipmap-anydpi-v26/ic_launcher_round.xml").getroot()
    if ET.tostring(launcher) != ET.tostring(round_icon):
        errors.append("round and standard adaptive icon XML differ")
    layers = {
        child.tag.rsplit("}", 1)[-1]: child.get(ANDROID_NS + "drawable")
        for child in launcher
    }
    expected_layers = {
        "background": "@color/chatplus_icon_background",
        "foreground": "@drawable/ic_chatplus_mark",
        "monochrome": "@drawable/ic_chatplus_monochrome",
    }
    if layers != expected_layers:
        errors.append("adaptive icon layers do not match Chat+ brand contract")

    foreground = ET.parse(ANDROID / "res/drawable/ic_chatplus_mark.xml").getroot()
    if foreground.tag.rsplit("}", 1)[-1] != "vector":
        errors.append("launcher foreground is not an Android VectorDrawable")
    paths = foreground.findall(".//path")
    stroke_colors = {path.get(ANDROID_NS + "strokeColor") for path in paths}
    required_colors = {
        "@color/chatplus_icon_cyan",
        "@color/chatplus_icon_blue",
        "@color/chatplus_icon_violet",
    }
    if len(paths) < 5 or not required_colors.issubset(stroke_colors):
        errors.append("launcher foreground does not contain the full C+ brand palette")

    color_root = ET.parse(ANDROID / "res/values/colors.xml").getroot()
    color_names = {node.get("name") for node in color_root.findall("color")}
    if not {
        "chatplus_icon_background",
        "chatplus_icon_cyan",
        "chatplus_icon_blue",
        "chatplus_icon_violet",
    }.issubset(color_names):
        errors.append("Chat+ launcher colors are missing from resources")

    tokens = json.loads((ROOT / "branding/brand.tokens.json").read_text(encoding="utf-8"))
    icon = tokens.get("icon", {})
    if tokens.get("application_id") != "io.github.mojealterego.chatplus":
        errors.append("brand application_id mismatch")
    if icon.get("symbol") != "C+ circuit ribbon":
        errors.append("brand icon symbol is not declared")
    if icon.get("vector_drawable") != "android/app/src/main/res/drawable/ic_chatplus_mark.xml":
        errors.append("brand token points to the wrong Android vector drawable")

    svg = ET.parse(ROOT / "branding/chatplus-mark.svg").getroot()
    if svg.tag.rsplit("}", 1)[-1] != "svg" or svg.get("viewBox") != "0 0 512 512":
        errors.append("SVG master is malformed or has an unexpected viewBox")
    monochrome = ET.parse(ANDROID / "res/drawable/ic_chatplus_monochrome.xml").getroot()
    if monochrome.tag.rsplit("}", 1)[-1] != "vector" or len(monochrome.findall(".//path")) < 5:
        errors.append("Android monochrome adaptive icon is missing or incomplete")

    if errors:
        raise ValueError("\n".join(errors))
    return [
        "manifest launcher references",
        "adaptive icon layers",
        "vector foreground and icon palette",
        "launcher color resources",
        "SVG source master and brand tokens",
        "monochrome adaptive layer",
    ]


def main() -> int:
    checks = validate()
    print(f"Chat+ brand validation: {len(checks)}/{len(checks)} PASS")
    for check in checks:
        print(f"PASS — {check}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
