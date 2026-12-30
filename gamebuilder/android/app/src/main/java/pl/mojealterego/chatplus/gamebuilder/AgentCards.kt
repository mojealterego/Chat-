package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
internal fun AgentsRuntimeCard(language: String) {
    // Wlasny runtime agentow (chatcore/agents_runtime.py): petla
    // narzedzi, limity krokow/kosztu, bramka confirmOverUsd,
    // pamiec sesji. Orkiestracja rol: chatcore/orchestration.py.
    var steps by remember { mutableStateOf(12) }
    var confirmOver by remember { mutableStateOf("0.00") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.agenci_runtime.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.agenci_runtime.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.limit_krokow", "liczba" to steps),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            ChoiceRow(language, tr(language, "karta.agenci_runtime.prog"),
                listOf("0.00", "0.10", "1.00"), confirmOver) {
                confirmOver = it
            }
            Text(tr(language, "karta.agenci_runtime.stopka"))
        }
    }
}

@Composable
internal fun BrowserAgentCard(language: String) {
    // Wlasny agent przegladarki (chatcore/browser_agent.py, zamiennik
    // browser-use): kontrakt krokow goto/click/type/extract/submit/
    // pay/send, limity krokow/kosztu, allowlista domen, zgoda
    // czlowieka przed akcja platna/wysylka (fail-closed), mock strony.
    var steps by remember { mutableStateOf(20) }
    var confirmPaid by remember { mutableStateOf(false) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.przegladarka.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.przegladarka.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.limit_krokow", "liczba" to steps),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { confirmPaid = !confirmPaid }) {
                    Text(tr(language, if (confirmPaid)
                        "karta.przegladarka.zgoda_tak"
                        else "karta.przegladarka.zgoda_nie"))
                }
            }
            Text(tr(language, "karta.przegladarka.stopka"))
        }
    }
}

@Composable
internal fun WorkflowCard(language: String) {
    // Wlasny silnik workflow (chatcore/workflow.py, zamiennik
    // dify/Flowise): wezly task/condition, bezpieczne warunki bez
    // eval, retry handlerow, dziennik przebiegu, limit krokow.
    var retries by remember { mutableStateOf(2) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.workflow.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.workflow.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (retries > 0) retries-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.retry", "liczba" to retries),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { retries++ }) { Text("+") }
            }
            Text(tr(language, "karta.workflow.stopka"))
        }
    }
}

@Composable
internal fun AgentsCard(language: String) {
    // Punkt 3 planu MVP: warstwa rol agentow (gamebuilder/agents/).
    // Na urzadzeniu dziala na razie kontrakt + mock deterministyczny;
    // prawdziwy model GGUF (llama.cpp, mmap, SHA-256) dochodzi po
    // wyborze wag przez uzytkownika — bez pobierania czegokolwiek.
    val roles = tr(language, "karta.agenci_llm.role").lines()
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.agenci_llm.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.agenci_llm.petla"))
            roles.forEach { Text("- $it") }
            Text(tr(language, "karta.agenci_llm.stopka"))
        }
    }
}
