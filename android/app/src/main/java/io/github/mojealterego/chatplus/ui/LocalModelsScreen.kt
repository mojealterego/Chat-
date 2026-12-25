package io.github.mojealterego.chatplus.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.observeAsState
import androidx.work.WorkInfo
import androidx.work.WorkManager
import io.github.mojealterego.chatplus.R
import io.github.mojealterego.chatplus.data.huggingface.HuggingFaceApi
import io.github.mojealterego.chatplus.data.model.ModelDownloadWorker
import io.github.mojealterego.chatplus.data.model.ModelStorage
import io.github.mojealterego.chatplus.data.model.ModelSettingsStore
import io.github.mojealterego.chatplus.data.security.HuggingFaceTokenVault
import io.github.mojealterego.chatplus.domain.model.GgufFile
import io.github.mojealterego.chatplus.domain.model.HfRepoId
import io.github.mojealterego.chatplus.domain.model.ModelRuntimeSettings
import io.github.mojealterego.chatplus.domain.model.ModelDownloadRequestPolicy
import io.github.mojealterego.chatplus.domain.model.ModelRuntimePreset
import io.github.mojealterego.chatplus.domain.model.ModelSizeFormatter
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File

private const val MAX_VISIBLE_GGUF_FILES = 60

@Composable
fun LocalModelsScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val tokenVault = remember { HuggingFaceTokenVault(context) }
    val settingsStore = remember { ModelSettingsStore(context) }
    var repositoryId by rememberSaveable { mutableStateOf("") }
    var revision by rememberSaveable { mutableStateOf("main") }
    var token by remember { mutableStateOf("") }
    var tokenMessage by remember { mutableStateOf<String?>(null) }
    var files by remember { mutableStateOf<List<GgufFile>>(emptyList()) }
    var resolvedRevision by remember { mutableStateOf("main") }
    var gated by remember { mutableStateOf(false) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var settings by remember { mutableStateOf(settingsStore.load()) }
    var installedModels by remember { mutableStateOf(emptyList<File>()) }

    fun refreshInstalled() {
        installedModels = ModelStorage.installedFiles(context)
    }

    LaunchedEffect(Unit) { refreshInstalled() }

    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack) { Text(stringResource(R.string.hf_back)) }
            Text(stringResource(R.string.local_models_title), style = MaterialTheme.typography.headlineSmall)
        }

        Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Hugging Face Hub", style = MaterialTheme.typography.titleMedium)
                OutlinedTextField(
                    value = repositoryId,
                    onValueChange = { repositoryId = it; error = null },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text(stringResource(R.string.hf_repo_label)) },
                    placeholder = { Text("owner/model-GGUF") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = revision,
                    onValueChange = { revision = it },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text(stringResource(R.string.hf_revision_label)) },
                    singleLine = true
                )
                OutlinedTextField(
                    value = token,
                    onValueChange = { token = it },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text(stringResource(R.string.hf_token_label)) },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        onClick = {
                            tokenMessage = runCatching {
                                if (token.isBlank()) tokenVault.clear() else tokenVault.save(token.trim())
                                token = ""
                                "Encrypted Hugging Face token saved on this device."
                            }.getOrElse { it.message ?: "Token could not be stored." }
                        }
                    ) { Text(stringResource(R.string.hf_save_token)) }
                    Button(
                        enabled = !loading,
                        onClick = {
                            if (!HfRepoId.isValid(repositoryId.trim())) {
                                error = "Use the Hugging Face owner/repository format."
                                return@Button
                            }
                            loading = true
                            error = null
                            files = emptyList()
                            scope.launch {
                                try {
                                    val result = withContext(Dispatchers.IO) {
                                        HuggingFaceApi(tokenVault::read).listGgufFiles(
                                            repositoryId.trim(),
                                            revision.trim().ifBlank { "main" }
                                        )
                                    }
                                    files = result.files
                                    resolvedRevision = result.resolvedRevision
                                    gated = result.gated
                                    if (result.files.isEmpty()) error = "No .gguf files were found in this repository."
                                } catch (failure: Exception) {
                                    error = failure.message ?: "Unable to inspect this Hugging Face repository."
                                } finally {
                                    loading = false
                                }
                            }
                        }
                    ) {
                        Text(if (loading) stringResource(R.string.hf_searching) else stringResource(R.string.hf_discover_gguf))
                    }
                }
                tokenMessage?.let { Text(it, color = MaterialTheme.colorScheme.primary) }
                if (gated) {
                    Text(
                        "This repository is gated. Accept its license on Hugging Face before downloading.",
                        color = MaterialTheme.colorScheme.error
                    )
                }
                Text(
                    stringResource(R.string.hf_storage_note),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                Text(
                    "Available model storage: ${ModelSizeFormatter.format(ModelStorage.root(context).usableSpace)}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        }

        if (files.isNotEmpty()) {
            Text("GGUF files · ${files.size}", style = MaterialTheme.typography.titleMedium)
            files.take(MAX_VISIBLE_GGUF_FILES).forEach { file ->
                GgufDownloadCard(
                    repositoryId = repositoryId.trim(),
                    revision = resolvedRevision,
                    file = file,
                    onDownloadQueued = { refreshInstalled() }
                )
            }
            if (files.size > MAX_VISIBLE_GGUF_FILES) {
                Text("Showing the first $MAX_VISIBLE_GGUF_FILES files. Narrow the repository or revision to inspect other files.")
            }
        }

        Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(stringResource(R.string.hf_model_settings), style = MaterialTheme.typography.titleMedium)
                Text("Quick profiles", style = MaterialTheme.typography.labelLarge)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    ModelRuntimePreset.values().forEach { preset ->
                        Button(
                            onClick = {
                                val presetSettings = preset.createSettings()
                                settingsStore.save(presetSettings)
                                settings = presetSettings
                            }
                        ) {
                            Text(preset.label)
                        }
                    }
                }
                SettingsIntField("Context tokens", settings.contextSize, 512, 131072) {
                    updateSettings(settings.copy(contextSize = it), settingsStore) { settings = it }
                }
                SettingsIntField("CPU threads", settings.threads, 1, 64) {
                    updateSettings(settings.copy(threads = it), settingsStore) { settings = it }
                }
                SettingsIntField("GPU layers", settings.gpuLayers, 0, 256) {
                    updateSettings(settings.copy(gpuLayers = it), settingsStore) { settings = it }
                }
                SettingsIntField("Batch size", settings.batchSize, 16, 4096) {
                    updateSettings(settings.copy(batchSize = it), settingsStore) { settings = it }
                }
                SettingsFloatField("Temperature", settings.temperature, 0f, 2f) {
                    updateSettings(settings.copy(temperature = it), settingsStore) { settings = it }
                }
                SettingsFloatField("Top-p", settings.topP, 0f, 1f) {
                    updateSettings(settings.copy(topP = it), settingsStore) { settings = it }
                }
                SettingsFloatField("Repeat penalty", settings.repeatPenalty, 0.5f, 2f) {
                    updateSettings(settings.copy(repeatPenalty = it), settingsStore) { settings = it }
                }
                SettingsToggle("Memory mapping (mmap)", settings.useMmap) {
                    updateSettings(settings.copy(useMmap = it, useMlock = settings.useMlock && it), settingsStore) { settings = it }
                }
                SettingsToggle("Lock model pages in RAM (mlock)", settings.useMlock, enabled = settings.useMmap) {
                    updateSettings(settings.copy(useMlock = it), settingsStore) { settings = it }
                }
                Text(
                    "Settings are persisted locally. They become active when the GGUF inference runtime is integrated; this screen does not claim that a model is already running.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }

        if (installedModels.isNotEmpty()) {
            Text("Installed models · ${installedModels.size}", style = MaterialTheme.typography.titleMedium)
            installedModels.forEach { model ->
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    shape = MaterialTheme.shapes.medium
                ) {
                    Column(Modifier.padding(12.dp)) {
                        Text(model.name, style = MaterialTheme.typography.bodyMedium)
                        Text(ModelSizeFormatter.format(model.length()), style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}

@Composable
private fun GgufDownloadCard(repositoryId: String, revision: String, file: GgufFile, onDownloadQueued: () -> Unit) {
    val context = LocalContext.current
    val workName = remember(repositoryId, file.path) {
        ModelDownloadWorker.uniqueWorkName(repositoryId, file.path)
    }
    val workInfos by WorkManager.getInstance(context)
        .getWorkInfosForUniqueWorkLiveData(workName)
        .observeAsState(initial = emptyList())
    val selectedRevisionTag = ModelDownloadRequestPolicy.revisionTagOrNull(revision)
    val work = workInfos.firstOrNull { info ->
        selectedRevisionTag != null && selectedRevisionTag in info.tags
    } ?: workInfos.firstOrNull()
    val percent = work?.progress?.getInt(ModelDownloadWorker.KEY_PROGRESS, 0) ?: 0
    val state = work?.state
    val matchesSelectedRevision = selectedRevisionTag != null && work?.tags?.contains(selectedRevisionTag) == true
    val isDownloadActive = state == WorkInfo.State.ENQUEUED || state == WorkInfo.State.RUNNING
    val isInstalledForSelectedRevision = state == WorkInfo.State.SUCCEEDED && matchesSelectedRevision

    LaunchedEffect(state, matchesSelectedRevision) {
        if (state == WorkInfo.State.SUCCEEDED && matchesSelectedRevision) {
            onDownloadQueued()
        }
    }
    val status = if (selectedRevisionTag == null) {
        "Invalid pinned model revision"
    } else {
        when (state) {
            WorkInfo.State.ENQUEUED ->
                if (matchesSelectedRevision) "Queued" else "Another model revision is queued"
            WorkInfo.State.RUNNING ->
                if (matchesSelectedRevision) "Downloading · $percent%" else "Downloading another model revision · $percent%"
            WorkInfo.State.SUCCEEDED ->
                if (matchesSelectedRevision) "Installed" else "A different revision was installed; download the selected revision"
            WorkInfo.State.FAILED ->
                if (matchesSelectedRevision) {
                    work?.outputData?.getString(ModelDownloadWorker.KEY_ERROR) ?: "Download failed"
                } else {
                    "Previous revision download failed"
                }
            WorkInfo.State.CANCELLED ->
                if (matchesSelectedRevision) "Cancelled" else "Previous revision download cancelled"
            else -> null
        }
    }

    Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
            Text(file.fileName, style = MaterialTheme.typography.titleSmall)
            Text(
                "${file.quantization} · ${ModelSizeFormatter.format(file.sizeBytes)}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            if (status != null) {
                Text(status, style = MaterialTheme.typography.bodySmall)
                if (state == WorkInfo.State.RUNNING || state == WorkInfo.State.ENQUEUED) {
                    LinearProgressIndicator(progress = percent / 100f, modifier = Modifier.fillMaxWidth())
                }
            }
            Button(
                enabled = selectedRevisionTag != null && !isDownloadActive && !isInstalledForSelectedRevision,
                onClick = {
                    ModelDownloadWorker.enqueue(context, repositoryId, revision, file)
                    onDownloadQueued()
                }
            ) {
                Text(
                    if (isInstalledForSelectedRevision) stringResource(R.string.hf_downloaded)
                    else stringResource(R.string.hf_download)
                )
            }
        }
    }
}

@Composable
private fun SettingsIntField(
    label: String,
    value: Int,
    minimum: Int,
    maximum: Int,
    onValue: (Int) -> Unit
) {
    var text by rememberSaveable { mutableStateOf(value.toString()) }
    LaunchedEffect(value) { text = value.toString() }
    val parsed = text.toIntOrNull()
    val invalid = text.isNotEmpty() && (parsed == null || parsed !in minimum..maximum)
    val commit: () -> Unit = {
        parsed?.takeIf { it in minimum..maximum }?.let(onValue)
    }
    OutlinedTextField(
        value = text,
        onValueChange = { text = it },
        modifier = Modifier.fillMaxWidth().onFocusChanged { if (!it.isFocused) commit() },
        label = { Text(label) },
        isError = invalid,
        supportingText = if (invalid) {
            { Text("Allowed range: $minimum–$maximum") }
        } else null,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions(onDone = { commit() }),
        singleLine = true
    )
}

@Composable
private fun SettingsFloatField(
    label: String,
    value: Float,
    minimum: Float,
    maximum: Float,
    onValue: (Float) -> Unit
) {
    var text by rememberSaveable { mutableStateOf(value.toString()) }
    LaunchedEffect(value) { text = value.toString() }
    val parsed = text.toFloatOrNull()
    val invalid = text.isNotEmpty() && (parsed == null || !parsed.isFinite() || parsed !in minimum..maximum)
    val commit: () -> Unit = {
        parsed?.takeIf { it.isFinite() && it in minimum..maximum }?.let(onValue)
    }
    OutlinedTextField(
        value = text,
        onValueChange = { text = it },
        modifier = Modifier.fillMaxWidth().onFocusChanged { if (!it.isFocused) commit() },
        label = { Text(label) },
        isError = invalid,
        supportingText = if (invalid) {
            { Text("Allowed range: $minimum–$maximum") }
        } else null,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions(onDone = { commit() }),
        singleLine = true
    )
}

@Composable
private fun SettingsToggle(
    label: String,
    checked: Boolean,
    enabled: Boolean = true,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Checkbox(checked = checked, enabled = enabled, onCheckedChange = onCheckedChange)
        Text(label, style = MaterialTheme.typography.bodyMedium)
    }
}

private fun updateSettings(candidate: ModelRuntimeSettings, store: ModelSettingsStore, onSaved: (ModelRuntimeSettings) -> Unit) {
    if (candidate.validate().isEmpty()) {
        store.save(candidate)
        onSaved(candidate)
    }
}
