package io.github.mojealterego.chatplus.domain.inference

import io.github.mojealterego.chatplus.domain.model.ModelRuntimeSettings

data class InferencePreflight(
    val accepted: Boolean,
    val estimatedKvBytes: Long,
    val estimatedWorkingBytes: Long,
    val reason: String
)

object InferencePreflightPolicy {
    fun check(
        modelBytes: Long,
        promptTokens: Int,
        availableRamBytes: Long,
        settings: ModelRuntimeSettings
    ): InferencePreflight {
        if (modelBytes <= 0L || promptTokens < 0 || availableRamBytes < 0L || settings.validate().isNotEmpty()) {
            return InferencePreflight(false, 0L, 0L, "Invalid model, prompt, RAM or runtime settings.")
        }
        if (promptTokens >= settings.contextSize) {
            return InferencePreflight(false, 0L, 0L, "Prompt exceeds context limit.")
        }
        val kv = settings.contextSize.toLong() * settings.batchSize * 4L
        val working = ((modelBytes + kv) * 5L) / 4L
        return InferencePreflight(working <= availableRamBytes, kv, working,
            if (working <= availableRamBytes) "OK" else "Insufficient RAM for model/context configuration.")
    }
}
