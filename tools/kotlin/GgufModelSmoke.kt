package io.github.mojealterego.chatplus.domain.model

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    expect(HfRepoId.isValid("bartowski/Qwen2.5-3B-Instruct-GGUF"), "valid HF repo ID")
    expect(!HfRepoId.isValid("https://huggingface.co/owner/model"), "reject URL as repo ID")
    expect(!HfRepoId.isValid("owner/../escape"), "reject traversal repo ID")

    val model = GgufFile.fromHub("Q4_K_M/model-Q4_K_M.gguf", 1024L, "a".repeat(64))
    expect(model.fileName == "model-Q4_K_M.gguf", "nested GGUF filename")
    expect(model.quantization == "Q4_K_M", "quantization detection")
    expect(model.sha256 == "a".repeat(64), "SHA-256 normalization")

    expect(runCatching { GgufFile.fromHub("../escape.gguf", 1L, null) }.isFailure, "reject traversal path")
    expect(runCatching { GgufFile.fromHub("model.bin", 1L, null) }.isFailure, "reject non-GGUF")
    expect(ModelSizeFormatter.format(1024L) == "1.00 KB", "size formatting")
    expect(ModelSizeFormatter.format(-1L) == "Unknown size", "unknown size formatting")
    expect(GgufFile.fromHub("model.gguf", -1L, null).sizeBytes == -1L, "unknown Hub file size retained")

    val defaults = ModelRuntimeSettings()
    expect(defaults.validate().isEmpty(), "default runtime settings valid")
    expect(ModelRuntimePreset.values().all { it.createSettings().validate().isEmpty() }, "all built-in runtime presets valid")
    expect(
        ModelRuntimeSettings(useMmap = false, useMlock = true).validate().isNotEmpty(),
        "mlock requires mmap"
    )
    val clamped = ModelRuntimeSettings(contextSize = 999999, threads = 0).normalized()
    expect(clamped.contextSize == 131072 && clamped.threads == 1, "runtime settings clamping")

    println("Chat+ GGUF domain smoke checks: PASS ($checks assertions)")
}
