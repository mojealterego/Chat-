package pl.mojealterego.chatplus.gamebuilder

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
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
                Surface(modifier = Modifier.fillMaxSize()) { ChatPlusApp() }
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

/**
 * Konsolidacja Chat+: nawigacja modulow w jednym szkielecie.
 * Moduly odpowiadaja mapie integracji 235 repozytoriow
 * (docs/INTEGRACJA-WSZYSTKICH.md, docs/STATUS.md).
 */
private enum class ChatModule(val label: String) {
    CZAT("Czat"), AGENCI("Agenci"), PRZEGLADARKA("Przegladarka"),
    WORKFLOW("Workflow"), GAME("Game Builder"), APP("App Builder"),
    FOTO("Foto"), WIDEO("Wideo"), GLOS("Glos"),
    MODELE("Modele"), INTEGRACJA("Integracja 235"),
    PRYWATNOSC("Prywatnosc")
}

@Composable
private fun ChatPlusApp() {
    var module by remember { mutableStateOf(ChatModule.CZAT) }
    Column(modifier = Modifier.fillMaxSize()) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Chat+", style = MaterialTheme.typography.headlineMedium)
            Text(
                "Jedna aplikacja: czat lokalny, Game Builder, App Builder, " +
                    "foto, wideo, glos, modele i integracja 235 repozytoriow. " +
                    "Koszt 0 zl, offline-first.",
                style = MaterialTheme.typography.bodyMedium
            )
        }
        Row(
            modifier = Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp)
        ) {
            ChatModule.values().forEach { m ->
                if (m == module) {
                    Button(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp)) { Text(m.label) }
                } else {
                    OutlinedButton(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp)) { Text(m.label) }
                }
            }
        }
        when (module) {
            ChatModule.CZAT -> ModuleScreen { ChatCard() }
            ChatModule.AGENCI -> ModuleScreen { AgentsRuntimeCard() }
            ChatModule.PRZEGLADARKA -> ModuleScreen { BrowserAgentCard() }
            ChatModule.WORKFLOW -> ModuleScreen { WorkflowCard() }
            ChatModule.GAME -> GameBuilderScreen()
            ChatModule.APP -> ModuleScreen { AppBuilderCard() }
            ChatModule.FOTO -> ModuleScreen { FotoCard() }
            ChatModule.WIDEO -> ModuleScreen { WideoCard() }
            ChatModule.GLOS -> ModuleScreen { GlosCard() }
            ChatModule.MODELE -> ModuleScreen { ModeleCard() }
            ChatModule.INTEGRACJA -> ModuleScreen { IntegracjaCard() }
            ChatModule.PRYWATNOSC -> ModuleScreen { PrywatnoscCard() }
        }
    }
}

@Composable
private fun ModuleScreen(content: @Composable () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) { content() }
}

@Composable
private fun InfoCard(title: String, lines: List<String>) {
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge)
            lines.forEach { Text("- $it") }
        }
    }
}

@Composable
private fun OperationListCard(
    title: String,
    intro: String,
    groups: List<Pair<String, List<String>>>
) {
    var selected by remember { mutableStateOf(groups.first().first) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge)
            Text(intro)
            Row(modifier = Modifier.horizontalScroll(rememberScrollState())) {
                groups.forEach { (name, _) ->
                    if (name == selected) {
                        Button(onClick = { selected = name }) { Text(name) }
                    } else {
                        OutlinedButton(onClick = { selected = name }) {
                            Text(name)
                        }
                    }
                }
            }
            groups.first { it.first == selected }.second.forEach { op ->
                Text("- $op")
            }
        }
    }
}


@Composable
private fun PrywatnoscCard() = OperationListCard(
    "Prywatnosc - bezpieczenstwo i dane",
    "Kod wlasny chatcore/privacy.py; sekrety tylko w Android " +
        "Keystore, nigdy w repo, eksportach ani logach.",
    listOf(
        "Sejf" to listOf(
            "Kontrakt SecretVault: put/get/delete, lista tylko nazw",
            "Android: klucz AES-GCM w Keystore, szyfrogram lokalnie",
            "Eksport odrzuca klucze wygladajace na sekrety (fail-closed)"
        ),
        "Dane" to listOf(
            "Eksport JSON z SHA-256, import weryfikuje hash i schemat",
            "Kategorie: profil, czaty, projekty gry/aplikacji, ustawienia, pamiec",
            "Usuwanie kategorii lub calosci po jawnym potwierdzeniu USUN"
        ),
        "Audyt i kopia" to listOf(
            "Dziennik audytu append-only z lancuchem hashy",
            "Kopia projektow Game/App Buildera: manifest SHA-256",
            "Odtwarzanie kopii fail-closed po weryfikacji"
        )
    )
)

@Composable
private fun FotoCard() = OperationListCard(
    "Foto - potok edycji (14 repozytoriow w rejestrze)",
    "Operacje niedestrukcyjne, presety, eksport bez GPS, " +
        "kolejka wsadowa (chatcore/photo_pipeline.py). " +
        "GIMP 3 + darktable GPL za zapora IPC/MCP.",
    listOf(
        "Presety" to listOf(
            "portret: balans bieli 5500K, ekspozycja +0.3 EV, " +
                "odszumianie, wyostrzanie",
            "krajobraz: ekspozycja -0.2 EV, mocne wyostrzanie",
            "noc: ekspozycja +1.0 EV, odszumianie 0.8, 3800K",
            "czarno-biale i miniaturka 800x800"
        ),
        "Operacje" to listOf(
            "crop / resize / rotate 90-180-270",
            "exposure EV -5..5, white_balance 2000..12000K",
            "denoise 0..1, sharpen 0..3 - zakresy walidowane",
            "oryginal nigdy nie jest nadpisywany"
        ),
        "Eksport" to listOf(
            "jpeg / png / webp / tiff, plan z sidecar JSON",
            "GPS usuwany z EXIF domyslnie (prywatnosc)",
            "kolejka: wiele zrodel x preset, deduplikacja, ponowienia"
        )
    )
)

@Composable
private fun WideoCard() = OperationListCard(
    "Wideo - potok montazu (4 repozytoria w rejestrze)",
    "Os czasu, napisy, eksport EDL/JSON/SRT " +
        "(chatcore/video_pipeline.py). Shotcut / Kdenlive GPL " +
        "za zapora IPC/MCP.",
    listOf(
        "Os czasu" to listOf(
            "dopisywanie ujec ripple - bez luk na sciezce",
            "przycinanie glowy/ogona z przesunieciem reszty",
            "usuwanie ujecia z domknieciem luki, podzial ujecia",
            "walidacja nakladek i czasow na kazdej sciezce"
        ),
        "Napisy" to listOf(
            "SRT import/eksport, walidacja czytelnosci",
            "maks. 21 znakow/s, min. 0.8 s, bez nachodzenia",
            "napis poza koncem osi czasu blokuje eksport"
        ),
        "Eksport" to listOf(
            "pakiet EDL + JSON + SRT dla adaptera studia",
            "JSON osi czasu w obie strony (roundtrip)",
            "eksport fail-closed przy bledach walidacji"
        )
    )
)

@Composable
private fun GlosCard() = OperationListCard(
    "Glos - potok STT/TTS (27 repozytoriow w rejestrze)",
    "Kolejka STT/TTS, normalizacja PL, zgody fail-closed " +
        "(chatcore/voice_pipeline.py). TTS po intake licencji " +
        "(Kokoro/Chatterbox), Piper jako proces zewnetrzny.",
    listOf(
        "TTS" to listOf(
            "normalizacja PL: liczby, godziny, kwoty slownie",
            "dzielenie na fragmenty, szacowany czas, manifest SHA-256",
            "klon glosu tylko z wazna zgoda - bez zgody zadanie " +
                "nie powstaje"
        ),
        "STT" to listOf(
            "walidacja WAV przed kolejkowaniem",
            "mock offline nie udaje rozpoznawania mowy",
            "whisper.cpp po intake licencji i wag"
        ),
        "Kolejka" to listOf(
            "deduplikacja zadan po hashu tresci",
            "manifest wynikow JSON z hashami plikow",
            "bledy silnika raportowane, nie ukrywane"
        )
    )
)

@Composable
private fun ModeleCard() = InfoCard("Modele GGUF (26 repozytoriow modele/RAG)", listOf(
    "Katalog: Granite 4.0 (Apache-2.0), Gemma (Gemma Terms), " +
        "DeepSeek-R1 distill (warunkowo), Falcon-H1 (warunkowo)",
    "Menedzer: pobieranie wznawialne, SHA-256 fail-closed, token w Keystore",
    "Silnik llama.cpp przypiety f7b4d5d; szkielet JNI/NDK gotowy",
    "Czeka: intake wag (SHA-256 per wariant) i build natywny na urzadzeniu"
))

@Composable
private fun IntegracjaCard() = InfoCard("Integracja 235 repozytoriow", listOf(
    "Pokrycie 235/235: fala 1 = 30, fala 2 = 79, fala 3 = 95, fala 4 = 31",
    "Decyzje: referencja 110, wlasny zamiennik 63, z atrybucja 37, " +
        "zapora copyleft 17, odrzucenia 7",
    "37/37 pozycji z atrybucja przypietych wersja, NOTICE kompletny",
    "Szczegoly: docs/INTEGRACJA-WSZYSTKICH.md i docs/STATUS.md"
))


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
        PreviewCard(project.rawJson)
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
private fun AgentsRuntimeCard() {
    // Wlasny runtime agentow (chatcore/agents_runtime.py): petla
    // narzedzi, limity krokow/kosztu, bramka confirmOverUsd,
    // pamiec sesji. Orkiestracja rol: chatcore/orchestration.py.
    var steps by remember { mutableStateOf(12) }
    var confirmOver by remember { mutableStateOf("0.00") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Agenci — runtime wlasny",
                style = MaterialTheme.typography.titleLarge)
            Text("Petla narzedzi: planner -> narzedzie -> wynik -> final")
            Text("Role gry: rezyser, mechanika, narracja, QA")
            Text("Role aplikacji: produkt, UX, dane, QA")
            Text("Pamiec sesji: wiadomosci, fakty, wyniki narzedzi")
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                OutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text("  Limit krokow: $steps  ",
                    modifier = Modifier.padding(top = 10.dp))
                OutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            ChoiceRow("confirmOverUsd (prog potwierdzenia kosztu)",
                listOf("0.00", "0.10", "1.00"), confirmOver) {
                confirmOver = it
            }
            Text(
                "Narzedzia lokalne kosztuja 0 zl; platne adaptery BYOK " +
                    "powyzej progu wymagaja potwierdzenia (fail-closed)."
            )
        }
    }
}

@Composable
private fun BrowserAgentCard() {
    // Wlasny agent przegladarki (chatcore/browser_agent.py, zamiennik
    // browser-use): kontrakt krokow goto/click/type/extract/submit/
    // pay/send, limity krokow/kosztu, allowlista domen, zgoda
    // czlowieka przed akcja platna/wysylka (fail-closed), mock strony.
    var steps by remember { mutableStateOf(20) }
    var confirmPaid by remember { mutableStateOf(false) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Przegladarka — agent wlasny",
                style = MaterialTheme.typography.titleLarge)
            Text("Plan krokow: goto -> click -> type -> extract")
            Text("Mock strony offline; prawdziwa przegladarka po tescie urzadzenia")
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                OutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text("  Limit krokow: $steps  ",
                    modifier = Modifier.padding(top = 10.dp))
                OutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                OutlinedButton(onClick = { confirmPaid = !confirmPaid }) {
                    Text(if (confirmPaid) "Zgoda na platne/wysylke: TAK"
                         else "Zgoda na platne/wysylke: NIE (fail-closed)")
                }
            }
            Text(
                "pay/submit/send bez zgody czlowieka nie sa wykonywane; " +
                    "domena poza allowlista blokuje plan."
            )
        }
    }
}

@Composable
private fun WorkflowCard() {
    // Wlasny silnik workflow (chatcore/workflow.py, zamiennik
    // dify/Flowise): wezly task/condition, bezpieczne warunki bez
    // eval, retry handlerow, dziennik przebiegu, limit krokow.
    var retries by remember { mutableStateOf(2) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Workflow — silnik wlasny",
                style = MaterialTheme.typography.titleLarge)
            Text("Graf wezlow: task -> condition -> task")
            Text("Warunki: porownania i and/or/not na zmiennych, bez eval")
            Text("Dziennik: kazdy wezel i kazda proba z wynikiem/bledem")
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                OutlinedButton(onClick = { if (retries > 0) retries-- }) {
                    Text("-")
                }
                Text("  Retry wezla: $retries  ",
                    modifier = Modifier.padding(top = 10.dp))
                OutlinedButton(onClick = { retries++ }) { Text("+") }
            }
            Text(
                "Brak handlera albo petla w grafie = fail-closed " +
                    "z wpisem w dzienniku."
            )
        }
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


// Punkt 6 planu MVP: Sandbox Preview — grywalny podglad JSON IR
// w aplikacji (interpreter deklaratywnych danych, zgodny z zakazem
// DCL Google Play; docelowo te sama role przejmuje osadzony Godot).
// Semantyka jak gamebuilder/preview.py: sceny, wybory z warunkami,
// zmienne i efekty set, QTE fail-forward. Bramka Play AI policy:
// oznaczenie tresci AI + zglaszanie w aplikacji (gamebuilder/policy.py).
private fun evalCondition(cond: String?, vars: Map<String, Any>): Boolean {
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
private fun PreviewCard(rawJson: String) {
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
            Text("Podglad gry (Sandbox Preview)",
                style = MaterialTheme.typography.titleLarge)
            Text("Tresc wygenerowana lub wspierana przez AI",
                style = MaterialTheme.typography.bodySmall)
            if (scene == null) {
                Text("Brak sceny $sceneId")
            } else {
                Text("${scene.getString("title")} (${scene.getString("kind")})",
                    style = MaterialTheme.typography.titleMedium)
                scene.optString("description").takeIf { it.isNotEmpty() }
                    ?.let { Text(it) }
                Text("Zmienne: " + vars.entries.joinToString { "${it.key}=${it.value}" },
                    style = MaterialTheme.typography.bodySmall)
                if (scene.getString("kind") == "ending") {
                    Text("Zakonczenie gry.")
                } else {
                    val choices = scene.optJSONArray("choices")
                    if (choices != null) for (i in 0 until choices.length()) {
                        val c = choices.getJSONObject(i)
                        if (!c.optBoolean("invisible") &&
                            evalCondition(c.optString("condition")
                                .takeIf { it.isNotEmpty() }, vars)) {
                            Button(onClick = {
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
                            Button(onClick = {
                                sceneId = scene.optString("next", sceneId)
                            }, modifier = Modifier.padding(end = 6.dp)) {
                                Text("QTE: sukces")
                            }
                            OutlinedButton(onClick = {
                                sceneId = scene.optString(
                                    "fail_forward", sceneId)
                            }) { Text("QTE: porazka") }
                        }
                    } else if (scene.has("next")) {
                        Button(onClick = { sceneId = scene.getString("next") }) {
                            Text("Dalej")
                        }
                    }
                }
                Row(modifier = Modifier.padding(top = 8.dp)) {
                    OutlinedButton(onClick = {
                        sceneId = root.getString("start_scene")
                        vars = initialVars
                    }, modifier = Modifier.padding(end = 6.dp)) {
                        Text("Od nowa")
                    }
                    OutlinedButton(onClick = { reported = true }) {
                        Text("Zglos nieodpowiednia tresc")
                    }
                }
                if (reported) Text(
                    "Zgloszenie przyjete (log audytu, bramka Play AI policy).")
            }
        }
    }
}

@Composable
private fun AppBuilderCard() {
    // App Builder (appbuilder/): Kreator Aplikacji analogiczny do
    // Kreatora Gier. Archetyp -> JSON IR aplikacji (ekrany, nawigacja,
    // formularze, dane, uprawnienia minimalne, AI policy) -> eksport
    // Kotlin/Compose i paczka offline .oxa. Integracja wszystkich
    // 235 repozytoriow: docs/INTEGRACJA-WSZYSTKICH.md.
    val archetypes = listOf(
        "lista-detail", "formularz", "dashboard", "czat", "sklep",
        "galeria-foto"
    )
    val screens = mapOf(
        "lista-detail" to "lista, szczegoly, edycja (formularz)",
        "formularz" to "formularz, dziekujemy",
        "dashboard" to "dashboard z wykresem, lista, edycja",
        "czat" to "czat AI (oznaczenie + zglaszanie), ustawienia",
        "sklep" to "katalog, produkt, koszyk",
        "galeria-foto" to "galeria, podglad (kamera z uzasadnieniem)"
    )
    var archetype by remember { mutableStateOf(archetypes[0]) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("App Builder", style = MaterialTheme.typography.titleLarge)
            Text("Archetyp -> JSON IR aplikacji -> Kotlin/Compose + paczka .oxa (0 zl)")
            ChoiceRow("Archetyp aplikacji", archetypes, archetype) {
                archetype = it
            }
            Text("Ekrany: ${screens[archetype]}")
            Text(
                "Walidator: osiagalnosc ekranow, martwe akcje, uprawnienia " +
                    "minimalne, AI policy. Mapa integracji 235 repozytoriow " +
                    "w docs/INTEGRACJA-WSZYSTKICH.md.",
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
private fun ChatCard() {
    // Czat lokalny (rdzen): kontrakt ModelEngine jak chatcore/contracts.py.
    // Domyslnie mock deterministyczny; prawdziwy silnik llama.cpp JNI
    // (commit f7b4d5d) wlaczy sie po intake wag GGUF (SHA-256 w katalogu)
    // i buildzie natywnym — patrz NATIVE-LLAMA.md. Fail-closed: bez
    // modelu nie udajemy odpowiedzi.
    val engine = remember { MockModelEngine() }
    val native = remember { LlamaCppModelEngine(null, null) }
    var history by remember { mutableStateOf(listOf<Pair<String, String>>()) }
    var input by remember { mutableStateOf("") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Czat lokalny (Chat+)", style = MaterialTheme.typography.titleLarge)
            Text("Silnik: ${engine.name}; llama.cpp: " +
                native.modelStatus()["state"])
            history.forEach { (role, text) ->
                Text("${if (role == "user") "Ty" else "Chat+"}: $text")
            }
            OutlinedTextField(
                value = input,
                onValueChange = { input = it },
                label = { Text("Wiadomosc") })
            Button(onClick = {
                val text = input.trim()
                if (text.isNotEmpty()) {
                    val answer = engine.generate(buildChatPrompt(history, text))
                    history = history + ("user" to text) + ("assistant" to answer)
                    input = ""
                }
            }) { Text("Wyslij") }
        }
    }
}
