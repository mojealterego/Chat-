package io.github.mojealterego.chatplus.domain.inference

import io.github.mojealterego.chatplus.domain.model.ModelRuntimeSettings

class FakeInferenceEngine(
    private val tokens: List<String> = listOf("Omega", " CPU", " ready")
) : InferenceEngine {
    private var loaded = false
    private var cancelled = false
    private var paused = false

    override fun load(modelPath: String, sha256: String, settings: ModelRuntimeSettings): Result<Unit> = runCatching {
        require(modelPath.isNotBlank()) { "Model path is required." }
        require(sha256.matches(Regex("[a-fA-F0-9]{64}"))) { "Model SHA-256 is required." }
        require(settings.validate().isEmpty()) { "Runtime settings are invalid." }
        loaded = true; cancelled = false; paused = false
    }

    override fun stream(prompt: String, onEvent: (InferenceEvent) -> Unit): Result<Unit> = runCatching {
        check(loaded) { "Model is not loaded." }
        require(prompt.isNotBlank()) { "Prompt is empty." }
        if (cancelled) { onEvent(InferenceEvent.Cancelled); return@runCatching }
        var count = 0
        for (token in tokens) {
            if (cancelled) { onEvent(InferenceEvent.Cancelled); return@runCatching }
            if (paused) return@runCatching
            onEvent(InferenceEvent.Token(token)); count += 1
        }
        onEvent(InferenceEvent.Completed(count))
    }

    override fun cancel(): Result<Unit> = runCatching { cancelled = true }
    override fun pause(): Result<Unit> = runCatching { paused = true }
    override fun resume(): Result<Unit> = runCatching { paused = false }
    override fun release(): Result<Unit> = runCatching { loaded = false; cancelled = true }
    override fun status(): Map<String, String> = mapOf("engine" to "fake", "loaded" to loaded.toString())
}
