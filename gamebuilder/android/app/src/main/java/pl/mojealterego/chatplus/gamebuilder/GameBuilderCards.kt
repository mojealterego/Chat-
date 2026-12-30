package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import org.json.JSONObject

@Composable
internal fun GameBuilderScreen(language: String) {
    val context = LocalContext.current
    val project = remember {
        val raw = context.assets.open("mala-gra-2d.json").bufferedReader().readText()
        val root = JSONObject(raw)
        val meta = root.getJSONObject("project")
        val scenes = root.getJSONArray("scenes")
        ProjectPreview(
            title = meta.getString("title"),
            archetype = meta.getString("archetype"),
            tier = meta.getString("tier"),
            sceneTitles = (0 until scenes.length()).map {
                val s = scenes.getJSONObject(it)
                "${s.getString("id")} (${s.getString("kind")}): ${s.getString("title")}"
            },
            rawJson = raw
        )
    }
    var rawJson by remember { mutableStateOf(project.rawJson) }
    val journal = remember { ProjectJournalState(project.rawJson) }
    var journalTick by remember { mutableStateOf(0) }
    var title by remember { mutableStateOf(project.title) }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) {
        Text(tr(language, "karta.game.tytul"), style = MaterialTheme.typography.headlineMedium)
        Text(
            tr(language, "karta.game.podtytul"),
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(vertical = 8.dp)
        )
        Card(modifier = Modifier.padding(vertical = 8.dp)) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(title, style = MaterialTheme.typography.titleLarge)
                Text("${project.archetype} / ${project.tier}")
                project.sceneTitles.forEach { Text("- $it") }
            }
        }
        WizardCard(language)
        ProjectsCard(language, "game", rawJson) { loaded ->
            journal.apply("load", loaded); journalTick++
            rawJson = loaded
            title = runCatching {
                JSONObject(loaded).getJSONObject("project")
                    .getString("title")
            }.getOrDefault(title)
        }
        UndoRedoBar(language, journal, journalTick) { restored ->
            rawJson = restored
            title = runCatching {
                JSONObject(restored).getJSONObject("project")
                    .getString("title")
            }.getOrDefault(title)
            journalTick++
        }
        key(rawJson) { PreviewCard(language, rawJson) }
        AgentsCard(language)
        Text(tr(language, "karta.game.podglad_ir"), style = MaterialTheme.typography.titleMedium)
        Text(
            rawJson,
            fontFamily = FontFamily.Monospace,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(top = 8.dp)
        )
    }
}
@Composable
internal fun WizardCard(language: String) {
    // Punkt 4 planu MVP: Kreator Gier (gamebuilder/wizard.py).
    // Wybor archetypu/stylu/tieru generuje szkielet JSON IR na
    // placeholderach (0 zl), przechodzacy walidator i walidatory QD
    // (DAG narracji, QTE fail-forward, budzety assetow). Na urzadzeniu
    // pokazujemy podsumowanie; pelny generator dziala w Pythonie,
    // port do Kotlin dochodzi z edytorem no-code (punkt 5).
    var archetype by remember { mutableStateOf("narrative") }
    var style by remember { mutableStateOf("noir") }
    var tier by remember { mutableStateOf("tier1_2d") }
    val scenes = mapOf(
        "runner" to tr(language, "karta.kreator.sceny_runner"),
        "platformer2d" to tr(language, "karta.kreator.sceny_platformer"),
        "puzzle" to tr(language, "karta.kreator.sceny_puzzle"),
        "narrative" to tr(language, "karta.kreator.sceny_narrative")
    )
    val budget = mapOf(
        "tier1_2d" to 25, "tier2_3d" to 50, "tier3_aa" to 100, "tier4_aaa" to 150
    )
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.kreator.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.kreator.podtytul"))
            ChoiceRow(language, tr(language, "karta.kreator.archetyp"),
                listOf("runner", "platformer2d", "puzzle", "narrative"),
                archetype) { archetype = it }
            ChoiceRow(language, tr(language, "karta.kreator.styl"),
                listOf("noir", "jasny", "retro", "minimal"),
                style) { style = it }
            ChoiceRow(language, tr(language, "karta.kreator.tier"),
                listOf("tier1_2d", "tier2_3d", "tier3_aa", "tier4_aaa"),
                tier) { tier = it }
            Text(tr(language, "karta.kreator.sceny", "sceny" to (scenes[archetype] ?: "")))
            Text(tr(language, "karta.kreator.budzet", "mb" to (budget[tier] ?: 0)))
            Text(tr(language, "karta.kreator.stopka"))
            Text(
                "{\"ir_version\":\"1.0\",\"project\":{\"archetype\":\"$archetype\"," +
                    "\"style\":\"$style\",\"tier\":\"$tier\"},\"start_scene\":\"menu\"}",
                fontFamily = FontFamily.Monospace,
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.padding(top = 8.dp)
            )
        }
    }
}


// Punkt 6 planu MVP: Sandbox Preview — grywalny podglad JSON IR
// w aplikacji (interpreter deklaratywnych danych, zgodny z zakazem
// DCL Google Play; docelowo te sama role przejmuje osadzony Godot).
// Semantyka jak gamebuilder/preview.py: sceny, wybory z warunkami,
// zmienne i efekty set, QTE fail-forward. Bramka Play AI policy:
// oznaczenie tresci AI + zglaszanie w aplikacji (gamebuilder/policy.py).
internal fun evalCondition(cond: String?, vars: Map<String, Any>): Boolean {
    if (cond.isNullOrBlank()) return true
    val m = Regex("""^([a-z][a-z0-9_]*)\s*(==|!=|>=|<=|>|<)\s*(.+)$""")
        .matchEntire(cond.trim()) ?: return false
    val (name, op, raw) = m.destructured
    val left = vars[name] ?: return false
    val right: Any = when (raw.trim()) {
        "true" -> true; "false" -> false
        else -> raw.trim().toIntOrNull() ?: raw.trim().trim('"')
    }
    return when (op) {
        "==" -> left.toString() == right.toString()
        "!=" -> left.toString() != right.toString()
        ">=" -> (left as? Number)?.toDouble()?.let {
            it >= (right as Number).toDouble() } ?: false
        "<=" -> (left as? Number)?.toDouble()?.let {
            it <= (right as Number).toDouble() } ?: false
        ">" -> (left as? Number)?.toDouble()?.let {
            it > (right as Number).toDouble() } ?: false
        else -> (left as? Number)?.toDouble()?.let {
            it < (right as Number).toDouble() } ?: false
    }
}

@Composable
internal fun PreviewCard(language: String, rawJson: String) {
    val root = remember { JSONObject(rawJson) }
    val scenes = remember {
        val arr = root.getJSONArray("scenes")
        (0 until arr.length()).associate {
            val sc = arr.getJSONObject(it); sc.getString("id") to sc
        }
    }
    val qteScenes = remember {
        val logic = root.optJSONArray("logic_nodes")
        val qteIds = mutableSetOf<String>()
        if (logic != null) for (i in 0 until logic.length()) {
            val n = logic.getJSONObject(i)
            if (n.getString("kind") == "qte") qteIds += n.getString("id")
        }
        scenes.filterValues { sc ->
            val refs = sc.optJSONArray("logic")
            refs != null && (0 until refs.length()).any {
                refs.getString(it) in qteIds }
        }.keys
    }
    val initialVars = remember {
        val vars = mutableMapOf<String, Any>()
        val arr = root.optJSONArray("variables")
        if (arr != null) for (i in 0 until arr.length()) {
            val v = arr.getJSONObject(i)
            vars[v.getString("id")] = v.get("initial")
        }
        vars.toMap()
    }
    var sceneId by remember { mutableStateOf(root.getString("start_scene")) }
    var vars by remember { mutableStateOf(initialVars) }
    var reported by remember { mutableStateOf(false) }
    val scene = scenes[sceneId]
    fun applySet(obj: JSONObject?) {
        if (obj == null) return
        val next = vars.toMutableMap()
        obj.keys().forEach { key ->
            val value = obj.get(key)
            next[key] = when {
                value is JSONObject && value.has("add") ->
                    ((next[key] as? Number)?.toInt() ?: 0) + value.getInt("add")
                value is JSONObject && value.optBoolean("toggle") ->
                    !(next[key] as? Boolean ?: false)
                else -> value
            }
        }
        vars = next
    }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.podglad.tytul"),
                style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.podglad.ai"),
                style = MaterialTheme.typography.bodySmall)
            if (scene == null) {
                Text(tr(language, "karta.podglad.brak_sceny", "id" to sceneId))
            } else {
                Text("${scene.getString("title")} (${scene.getString("kind")})",
                    style = MaterialTheme.typography.titleMedium)
                scene.optString("description").takeIf { it.isNotEmpty() }
                    ?.let { Text(it) }
                Text(tr(language, "karta.podglad.zmienne", "wartosci" to
                    vars.entries.joinToString { "${it.key}=${it.value}" }),
                    style = MaterialTheme.typography.bodySmall)
                if (scene.getString("kind") == "ending") {
                    Text(tr(language, "karta.podglad.zakonczenie"))
                } else {
                    val choices = scene.optJSONArray("choices")
                    if (choices != null) for (i in 0 until choices.length()) {
                        val c = choices.getJSONObject(i)
                        if (!c.optBoolean("invisible") &&
                            evalCondition(c.optString("condition")
                                .takeIf { it.isNotEmpty() }, vars)) {
                            A11yButton(onClick = {
                                applySet(c.optJSONObject("set"))
                                sceneId = c.getString("target")
                                scenes[sceneId]?.let {
                                    applySet(it.optJSONObject("set")) }
                            }, modifier = Modifier.padding(vertical = 2.dp)) {
                                Text(c.getString("label"))
                            }
                        }
                    }
                    if (sceneId in qteScenes) {
                        Row {
                            A11yButton(onClick = {
                                sceneId = scene.optString("next", sceneId)
                            }, modifier = Modifier.padding(end = 6.dp)) {
                                Text(tr(language, "karta.podglad.qte_sukces"))
                            }
                            A11yOutlinedButton(onClick = {
                                sceneId = scene.optString(
                                    "fail_forward", sceneId)
                            }) { Text(tr(language, "karta.podglad.qte_porazka")) }
                        }
                    } else if (scene.has("next")) {
                        A11yButton(onClick = { sceneId = scene.getString("next") }) {
                            Text(tr(language, "akcja.dalej"))
                        }
                    }
                }
                Row(modifier = Modifier.padding(top = 8.dp)) {
                    A11yOutlinedButton(onClick = {
                        sceneId = root.getString("start_scene")
                        vars = initialVars
                    }, modifier = Modifier.padding(end = 6.dp)) {
                        Text(tr(language, "akcja.od_nowa"))
                    }
                    A11yOutlinedButton(onClick = { reported = true }) {
                        Text(tr(language, "akcja.zglos"))
                    }
                }
                if (reported) Text(
                    tr(language, "karta.podglad.zgloszono"))
            }
        }
    }
}
