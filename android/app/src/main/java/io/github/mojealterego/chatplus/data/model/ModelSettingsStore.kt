package io.github.mojealterego.chatplus.data.model

import android.content.Context
import io.github.mojealterego.chatplus.domain.model.ModelRuntimeSettings

class ModelSettingsStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "chatplus_model_runtime",
        Context.MODE_PRIVATE
    )

    fun load(): ModelRuntimeSettings = ModelRuntimeSettings(
        contextSize = preferences.getInt("context_size", 4096),
        threads = preferences.getInt("threads", Runtime.getRuntime().availableProcessors().coerceIn(1, 8)),
        gpuLayers = preferences.getInt("gpu_layers", 0),
        batchSize = preferences.getInt("batch_size", 512),
        temperature = preferences.getFloat("temperature", 0.7f),
        topP = preferences.getFloat("top_p", 0.9f),
        repeatPenalty = preferences.getFloat("repeat_penalty", 1.1f),
        useMmap = preferences.getBoolean("use_mmap", true),
        useMlock = preferences.getBoolean("use_mlock", false)
    ).normalized()

    fun save(settings: ModelRuntimeSettings) {
        val errors = settings.validate()
        require(errors.isEmpty()) { errors.joinToString(" ") }
        check(
            preferences.edit()
                .putInt("context_size", settings.contextSize)
                .putInt("threads", settings.threads)
                .putInt("gpu_layers", settings.gpuLayers)
                .putInt("batch_size", settings.batchSize)
                .putFloat("temperature", settings.temperature)
                .putFloat("top_p", settings.topP)
                .putFloat("repeat_penalty", settings.repeatPenalty)
                .putBoolean("use_mmap", settings.useMmap)
                .putBoolean("use_mlock", settings.useMlock)
                .commit()
        ) { "Unable to persist model runtime settings." }
    }
}
