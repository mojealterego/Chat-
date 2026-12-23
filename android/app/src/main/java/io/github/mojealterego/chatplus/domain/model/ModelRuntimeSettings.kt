package io.github.mojealterego.chatplus.domain.model

data class ModelRuntimeSettings(
    val contextSize: Int = 4096,
    val threads: Int = Runtime.getRuntime().availableProcessors().coerceIn(1, 8),
    val gpuLayers: Int = 0,
    val batchSize: Int = 512,
    val temperature: Float = 0.7f,
    val topP: Float = 0.9f,
    val repeatPenalty: Float = 1.1f,
    val useMmap: Boolean = true,
    val useMlock: Boolean = false
) {
    fun validate(): List<String> = buildList {
        if (contextSize !in 512..131072) add("Context size must be between 512 and 131072 tokens.")
        if (threads !in 1..64) add("CPU threads must be between 1 and 64.")
        if (gpuLayers !in 0..256) add("GPU layers must be between 0 and 256.")
        if (batchSize !in 16..4096) add("Batch size must be between 16 and 4096.")
        if (!temperature.isFinite() || temperature !in 0f..2f) add("Temperature must be between 0 and 2.")
        if (!topP.isFinite() || topP !in 0f..1f) add("Top-p must be between 0 and 1.")
        if (!repeatPenalty.isFinite() || repeatPenalty !in 0.5f..2f) add("Repeat penalty must be between 0.5 and 2.")
        if (useMlock && !useMmap) add("Memory locking requires memory mapping.")
    }

    fun normalized(): ModelRuntimeSettings = copy(
        contextSize = contextSize.coerceIn(512, 131072),
        threads = threads.coerceIn(1, 64),
        gpuLayers = gpuLayers.coerceIn(0, 256),
        batchSize = batchSize.coerceIn(16, 4096),
        temperature = temperature.coerceIn(0f, 2f),
        topP = topP.coerceIn(0f, 1f),
        repeatPenalty = repeatPenalty.coerceIn(0.5f, 2f),
        useMlock = useMlock && useMmap
    )
}


enum class ModelRuntimePreset(val label: String) {
    LOW_MEMORY("Low memory"),
    BALANCED("Balanced"),
    LONG_CONTEXT("Long context");

    fun createSettings(): ModelRuntimeSettings {
        val cpuThreads = Runtime.getRuntime().availableProcessors().coerceIn(1, 8)
        return when (this) {
            LOW_MEMORY -> ModelRuntimeSettings(
                contextSize = 2048,
                threads = cpuThreads.coerceAtMost(4),
                gpuLayers = 0,
                batchSize = 128,
                temperature = 0.7f,
                topP = 0.9f,
                repeatPenalty = 1.1f,
                useMmap = true,
                useMlock = false
            )
            BALANCED -> ModelRuntimeSettings(
                contextSize = 4096,
                threads = cpuThreads,
                gpuLayers = 0,
                batchSize = 256,
                temperature = 0.7f,
                topP = 0.9f,
                repeatPenalty = 1.1f,
                useMmap = true,
                useMlock = false
            )
            LONG_CONTEXT -> ModelRuntimeSettings(
                contextSize = 8192,
                threads = cpuThreads,
                gpuLayers = 0,
                batchSize = 512,
                temperature = 0.7f,
                topP = 0.9f,
                repeatPenalty = 1.1f,
                useMmap = true,
                useMlock = false
            )
        }
    }
}
