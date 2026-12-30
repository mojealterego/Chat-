package pl.mojealterego.chatplus.gamebuilder

/**
 * Karta Modele: lista katalogu GGUF ze statusem intake i stanem
 * pliku na urzadzeniu. Przycisk pobrania aktywny tylko bez blokady
 * fail-closed (downloadBlockerKey); do intake wag wszystkie modele
 * pokazuja powod blokady i nic nie jest pobierane.
 */
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

@Composable
internal fun ModeleCard(language: String) {
    val context = LocalContext.current
    val files = remember { ModelFiles(context) }
    val tokenStore = remember { KeystoreTokenStore(context) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.modele.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            tr(language, "karta.modele.linie").lines()
                .forEach { Text("- $it") }
            Text(
                tr(language, "karta.modele.token") + ": " +
                    tr(language, if (tokenStore.hasToken())
                        "karta.modele.token_ustawiony"
                    else "karta.modele.token_brak"))
            MODEL_CATALOG.forEach { model ->
                ModelRow(language, model, files)
            }
        }
    }
}

@Composable
private fun ModelRow(
    language: String, model: CatalogModel, files: ModelFiles
) {
    val blocker = downloadBlockerKey(model)
    val stateKey = when (files.state(model)) {
        ModelState.ABSENT -> "karta.modele.stan_brak"
        ModelState.PARTIAL -> "karta.modele.stan_czesciowy"
        ModelState.READY -> "karta.modele.stan_gotowy"
        ModelState.UNVERIFIED -> "karta.modele.stan_niezweryfikowany"
    }
    Column(modifier = Modifier.padding(vertical = 6.dp)) {
        Text(model.name, style = MaterialTheme.typography.titleMedium)
        Text(model.license)
        val statusKey = when (model.intake) {
            IntakeStatus.PRZYGOTOWANY ->
                "karta.modele.status_przygotowany"
            IntakeStatus.GOTOWY_DO_POBRANIA ->
                "karta.modele.status_gotowy_do_pobrania"
            IntakeStatus.POBRANY -> "karta.modele.status_pobrany"
            IntakeStatus.ZWERYFIKOWANY ->
                "karta.modele.status_zweryfikowany"
            IntakeStatus.ZABLOKOWANY_LICENCYJNIE ->
                "karta.modele.status_zablokowany_licencyjnie"
        }
        Text(tr(language, "karta.modele.intake") + ": " +
            tr(language, statusKey))
        Text(tr(language, "karta.modele.stan") + ": " +
            tr(language, stateKey))
        if (model.sizeEstimateGb != null) {
            Text(tr(language, "karta.modele.szacunek") +
                ": ~" + model.sizeEstimateGb + " GB, RAM ~" +
                model.ramEstimateGb + " GB")
        }
        if (blocker != null) {
            Text(tr(language, blocker))
        }
        A11yOutlinedButton(
            onClick = { /* pobieranie rusza po intake wag */ },
            enabled = blocker == null,
            contentDescription = tr(language, "karta.modele.pobierz") +
                " " + model.name
        ) {
            Text(tr(language, "karta.modele.pobierz"))
        }
    }
}
