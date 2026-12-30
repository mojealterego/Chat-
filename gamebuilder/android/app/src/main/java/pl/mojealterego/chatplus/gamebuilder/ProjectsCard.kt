package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts

// Lista trwalych projektow JSON IR (ProjectStore.kt): zapis biezacego,
// wczytywanie i usuwanie z potwierdzeniem (AlertDialog). Teksty:
// chatcore/i18n.py (karta.projekty.*).

@Composable
internal fun ProjectsCard(
    language: String,
    kind: String,
    currentJson: String,
    onLoad: (String) -> Unit
) {
    val context = LocalContext.current
    val store = remember { FileProjectStore(context) }
    var refresh by remember { mutableStateOf(0) }
    var status by remember { mutableStateOf("") }
    var pendingDelete by remember { mutableStateOf<ProjectMeta?>(null) }
    val exportLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument(PackageIo.MIME)) { uri ->
        if (uri != null) {
            status = runCatching {
                val bytes = PackageIo.exportPackage(kind, currentJson)
                context.contentResolver.openOutputStream(uri)?.use {
                    it.write(bytes)
                } ?: error("strumien")
                tr(language, "karta.projekty.wyeksportowano")
            }.getOrElse { tr(language, "karta.projekty.blad") }
        }
    }
    val importLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            status = runCatching {
                val bytes = context.contentResolver
                    .openInputStream(uri)?.use { it.readBytes() }
                    ?: error("strumien")
                // Weryfikacja manifestu SHA-256 przed zapisem.
                val raw = PackageIo.importPackage(kind, bytes)
                val meta = store.save(kind, raw)
                refresh++
                tr(language, "karta.projekty.zaimportowano",
                    "nazwa" to meta.title)
            }.getOrElse { tr(language, "karta.projekty.blad") }
        }
    }
    val projects = remember(refresh) {
        runCatching { store.list(kind) }.getOrDefault(emptyList())
    }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                tr(language, "karta.projekty.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() }
            )
            A11yButton(onClick = {
                status = runCatching {
                    val meta = store.save(kind, currentJson)
                    refresh++
                    tr(language, "karta.projekty.zapisano",
                        "nazwa" to meta.title)
                }.getOrElse {
                    tr(language, "karta.projekty.blad")
                }
            }) { Text(tr(language, "karta.projekty.zapisz")) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = {
                    exportLauncher.launch(
                        "projekt" + PackageIo.extension(kind))
                }) {
                    Text(tr(language, "karta.projekty.eksportuj"))
                }
                A11yOutlinedButton(
                    onClick = {
                        importLauncher.launch(arrayOf(PackageIo.MIME))
                    },
                    modifier = Modifier.padding(start = 6.dp)
                ) {
                    Text(tr(language, "karta.projekty.importuj"))
                }
            }
            if (projects.isEmpty()) {
                Text(tr(language, "karta.projekty.pusty"))
            }
            projects.forEach { meta ->
                Text(
                    tr(language, "karta.projekty.pozycja",
                        "nazwa" to meta.title,
                        "archetyp" to meta.archetype)
                )
                Row(modifier = Modifier.padding(vertical = 4.dp)) {
                    A11yOutlinedButton(onClick = {
                        status = runCatching {
                            onLoad(store.load(kind, meta.id))
                            tr(language, "karta.projekty.wczytano",
                                "nazwa" to meta.title)
                        }.getOrElse {
                            tr(language, "karta.projekty.blad")
                        }
                    }) {
                        Text(tr(language, "karta.projekty.wczytaj"))
                    }
                    A11yOutlinedButton(
                        onClick = { pendingDelete = meta },
                        modifier = Modifier.padding(start = 6.dp)
                    ) {
                        Text(tr(language, "karta.projekty.usun"))
                    }
                }
            }
            if (status.isNotEmpty()) Text(status)
        }
    }
    pendingDelete?.let { meta ->
        AlertDialog(
            onDismissRequest = { pendingDelete = null },
            title = { Text(tr(language, "karta.projekty.usun_tytul")) },
            text = {
                Text(tr(language, "karta.projekty.usun_tresc",
                    "nazwa" to meta.title))
            },
            confirmButton = {
                A11yButton(onClick = {
                    status = runCatching {
                        store.delete(kind, meta.id, confirmed = true)
                        refresh++
                        tr(language, "karta.projekty.usunieto",
                            "nazwa" to meta.title)
                    }.getOrElse {
                        tr(language, "karta.projekty.blad")
                    }
                    pendingDelete = null
                }) { Text(tr(language, "karta.projekty.usun")) }
            },
            dismissButton = {
                A11yOutlinedButton(
                    onClick = { pendingDelete = null }
                ) { Text(tr(language, "karta.projekty.anuluj")) }
            }
        )
    }
}
