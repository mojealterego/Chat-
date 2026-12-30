#!/usr/bin/env python3
"""Eksporter JSON IR App Buildera -> szkielet Kotlin/Compose (tekstowy).

Generuje: MainActivity.kt (nawigacja miedzy ekranami, placeholdery
komponentow), Models.kt (data class z modeli danych), AndroidManifest.xml
(tylko uprawnienia z IR — minimalnosc), README eksportu.
Kod wlasny generatora; wygenerowany szkielet to punkt startu, logika
biznesowa (Room, siec) dochodzi w kolejnych punktach.
Uzycie: python3 export_kotlin.py <aplikacja.json> <katalog-wyjsciowy>
"""
import json
import pathlib
import sys

from validator import validate

KT_TYPES = {"string": "String", "int": "Int", "float": "Double",
            "bool": "Boolean", "date": "String", "image": "String",
            "money": "Double"}
ANDROID_PERMISSIONS = {
    "internet": "android.permission.INTERNET",
    "camera": "android.permission.CAMERA",
    "microphone": "android.permission.RECORD_AUDIO",
    "location": "android.permission.ACCESS_FINE_LOCATION",
    "contacts": "android.permission.READ_CONTACTS",
    "notifications": "android.permission.POST_NOTIFICATIONS",
    "storage": "android.permission.READ_MEDIA_IMAGES",
    "sms": "android.permission.SEND_SMS",
}


def _pascal(s):
    return "".join(p.capitalize() for p in s.replace("_", "-").split("-") if p)


def export(doc):
    """Zwraca dict {sciezka wzgledna: tresc}."""
    rep = validate(doc)
    if not rep.ok:
        raise ValueError("niepoprawny JSON IR: " + "; ".join(rep.errors))
    app = doc["app"]
    pkg = app.get("package") or "pl.mojealterego.aplikacja"
    files = {}

    models = ["package " + pkg, ""]
    for m in doc.get("data_models") or []:
        fields = ", ".join(
            f"val {_camel(f['id'])}: {KT_TYPES.get(f['type'], 'String')}"
            for f in m["fields"])
        models.append(f"data class {_pascal(m['id'])}({fields})")
    files["Models.kt"] = "\n".join(models) + "\n"

    screens = doc["screens"]
    lines = [
        "package " + pkg, "",
        "import android.os.Bundle",
        "import androidx.activity.ComponentActivity",
        "import androidx.activity.compose.setContent",
        "import androidx.compose.foundation.layout.Column",
        "import androidx.compose.foundation.layout.fillMaxSize",
        "import androidx.compose.foundation.layout.padding",
        "import androidx.compose.material3.Button",
        "import androidx.compose.material3.MaterialTheme",
        "import androidx.compose.material3.Surface",
        "import androidx.compose.material3.Text",
        "import androidx.compose.runtime.Composable",
        "import androidx.compose.runtime.getValue",
        "import androidx.compose.runtime.mutableStateOf",
        "import androidx.compose.runtime.remember",
        "import androidx.compose.runtime.setValue",
        "import androidx.compose.ui.Modifier",
        "import androidx.compose.ui.unit.dp", "",
        f"// Wygenerowano z JSON IR App Buildera: {app['title']} "
        f"({app['archetype']}). Placeholder-first, 0 zl.",
        "class MainActivity : ComponentActivity() {",
        "    override fun onCreate(savedInstanceState: Bundle?) {",
        "        super.onCreate(savedInstanceState)",
        "        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { App() } } }",
        "    }", "}", "",
        "@Composable",
        "fun App() {",
        f'    var screen by remember {{ mutableStateOf("{doc["start_screen"]}") }}',
        "    when (screen) {",
    ]
    for s in screens:
        lines.append(f'        "{s["id"]}" -> {_pascal(s["id"])}Screen '
                     f'{{ screen = it }}')
    lines += ["    }", "}", ""]
    for s in screens:
        lines.append("@Composable")
        lines.append(f"fun {_pascal(s['id'])}Screen(navigate: (String) -> Unit) {{")
        lines.append("    Column(Modifier.fillMaxSize().padding(16.dp)) {")
        lines.append(f'        Text("{s["title"]}", '
                     "style = MaterialTheme.typography.headlineMedium)")
        for c in s.get("components") or []:
            note = f"komponent {c['kind']}"
            if c.get("model"):
                note += f" / model {c['model']}"
            lines.append(f'        Text("[{note}]")')
            if c.get("generated_ai"):
                disclosure = (doc.get("ai_policy") or {}).get("disclosure", "")
                lines.append(f'        Text("{disclosure}")')
        for a in s.get("actions") or []:
            if a["kind"] == "navigate" or (a.get("target") and
                                           a["kind"] in ("submit", "save", "delete")):
                lines.append(f'        Button(onClick = {{ navigate("{a["target"]}") }}) '
                             f'{{ Text("{a["label"]}") }}')
            else:
                lines.append(f'        Button(onClick = {{ /* TODO: {a["kind"]} */ }}) '
                             f'{{ Text("{a["label"]}") }}')
        lines += ["    }", "}", ""]
    files["MainActivity.kt"] = "\n".join(lines)

    perms = "".join(
        f'    <uses-permission android:name="{ANDROID_PERMISSIONS[p["name"]]}" />\n'
        for p in doc.get("permissions") or [] if p["name"] in ANDROID_PERMISSIONS)
    files["AndroidManifest.xml"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
        + perms +
        '    <application android:label="' + app["title"] + '">\n'
        '        <activity android:name=".MainActivity" android:exported="true">\n'
        '            <intent-filter>\n'
        '                <action android:name="android.intent.action.MAIN" />\n'
        '                <category android:name="android.intent.category.LAUNCHER" />\n'
        '            </intent-filter>\n'
        '        </activity>\n    </application>\n</manifest>\n')
    files["README.md"] = (
        f"# {app['title']} — eksport App Buildera\n\n"
        f"Archetyp: {app['archetype']}. Szkielet Kotlin/Compose z JSON IR "
        "(placeholder-first). Uprawnienia w manifeście = tylko te z IR "
        "(walidator pilnuje minimalnosci). Logika danych (Room/siec) "
        "dochodzi w kolejnych punktach.\n")
    return files


def _camel(s):
    parts = s.replace("_", "-").split("-")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    doc = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    out = pathlib.Path(argv[2])
    for rel, content in export(doc).items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
