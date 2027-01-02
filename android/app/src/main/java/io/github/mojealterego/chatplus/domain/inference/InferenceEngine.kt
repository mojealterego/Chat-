package io.github.mojealterego.chatplus.domain.inference

import io.github.mojealterego.chatplus.domain.model.ModelRuntimeSettings

sealed interface InferenceEvent {
    data class Token(val value: String) : InferenceEvent
    data class Completed(val tokenCount: Int) : InferenceEvent
    data class Failed(val reason: String) : InferenceEvent
    data object Cancelled : InferenceEvent
}

interface InferenceEngine {
    fun load(modelPath: String, sha256: String, settings: ModelRuntimeSettings): Result<Unit>
    fun stream(prompt: String, onEvent: (InferenceEvent) -> Unit): Result<Unit>
    fun cancel(): Result<Unit>
    fun pause(): Result<Unit>
    fun resume(): Result<Unit>
    fun release(): Result<Unit>
    fun status(): Map<String, String>
}
