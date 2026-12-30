package pl.mojealterego.chatplus.gamebuilder

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import org.json.JSONObject

/**
 * Punkt 2 planu MVP: szkielet aplikacji.
 * Ekran Game Buildera: lista projektow i podglad JSON IR
 * przykladowego projektu (assets/mala-gra-2d.json, ten sam plik co
 * gamebuilder/examples/). Edytor no-code, lokalny LLM i eksport
 * Godot dochodza w kolejnych punktach planu.
 */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) { GameBuilderScreen() }
            }
        }
    }
}

private data class ProjectPreview(
    val title: String,
    val archetype: String,
    val tier: String,
    val sceneTitles: List<String>,
    val rawJson: String
)

@Composable
private fun GameBuilderScreen() {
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
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) {
        Text("Chat+ Game Builder", style = MaterialTheme.typography.headlineMedium)
        Text(
            "Projekty (JSON IR v1.0) — koszt 0 zl, placeholder-first",
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(vertical = 8.dp)
        )
        Card(modifier = Modifier.padding(vertical = 8.dp)) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(project.title, style = MaterialTheme.typography.titleLarge)
                Text("${project.archetype} / ${project.tier}")
                project.sceneTitles.forEach { Text("- $it") }
            }
        }
        WizardCard()
        AgentsCard()
        Text("Podglad JSON IR", style = MaterialTheme.typography.titleMedium)
        Text(
            project.rawJson,
            fontFamily = FontFamily.Monospace,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(top = 8.dp)
        )
    }
}


@Composable
private fun AgentsCard() {
    // Punkt 3 planu MVP: warstwa rol agentow (gamebuilder/agents/).
    // Na urzadzeniu dziala na razie kontrakt + mock deterministyczny;
    // prawdziwy model GGUF (llama.cpp, mmap, SHA-256) dochodzi po
    // wyborze wag przez uzytkownika — bez pobierania czegokolwiek.
    val roles = listOf(
        "Rezyser / GDD — szkielet gry z briefu",
        "Mechanika — wezly logiki i zmienne",
        "Narracja — graf dialogow bez slepych uliczek",
        "QA / walidator — poprawki wg bledow walidatora"
    )
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Agenci (lokalny LLM)", style = MaterialTheme.typography.titleLarge)
            Text("Petla: prompt -> model -> walidator JSON IR -> poprawka")
            roles.forEach { Text("- $it") }
            Text(
                "Silnik: mock deterministyczny (offline, 0 zl). " +
                    "Docelowo llama.cpp GGUF po weryfikacji SHA-256 modelu."
            )
        }
    }
}

@Composable
private fun ChoiceRow(
    label: String,
    options: List<String>,
    selected: String,
    onSelect: (String) -> Unit
) {
    Text(label, style = MaterialTheme.typography.titleSmall)
    Row(modifier = Modifier.padding(vertical = 4.dp)) {
        options.forEach { option ->
            if (option == selected) {
                Button(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp)) { Text(option) }
            } else {
                OutlinedButton(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp)) { Text(option) }
            }
        }
    }
}

@Composable
private fun WizardCard() {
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
        "runner" to "menu, bieg, 2 zakonczenia",
        "platformer2d" to "menu, poziom1, most (QTE fail-forward), brzeg, 2 zakonczenia",
        "puzzle" to "menu, plansza, podpowiedz, zakonczenie",
        "narrative" to "menu, 2 rozdzialy (DAG, wybor niewidoczny), QTE fail-forward, 3 zakonczenia"
    )
    val budget = mapOf(
        "tier1_2d" to 25, "tier2_3d" to 50, "tier3_aa" to 100, "tier4_aaa" to 150
    )
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Kreator Gier", style = MaterialTheme.typography.titleLarge)
            Text("Archetyp + styl + tier -> JSON IR (placeholder-first, 0 zl)")
            ChoiceRow("Archetyp",
                listOf("runner", "platformer2d", "puzzle", "narrative"),
                archetype) { archetype = it }
            ChoiceRow("Styl",
                listOf("noir", "jasny", "retro", "minimal"),
                style) { style = it }
            ChoiceRow("Tier",
                listOf("tier1_2d", "tier2_3d", "tier3_aa", "tier4_aaa"),
                tier) { tier = it }
            Text("Sceny: ${scenes[archetype]}")
            Text("Budzet assetow na scene (QD): ${budget[tier]} MB")
            Text(
                "GDD: 16 sekcji, szkielet z briefu (draft/todo), " +
                    "zatwierdzenie sekcji to bramka czlowieka."
            )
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
