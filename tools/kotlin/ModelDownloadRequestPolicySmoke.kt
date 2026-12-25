package io.github.mojealterego.chatplus.domain.model

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    val repo = "owner/model"
    val revision = "a".repeat(40)
    val digest = "b".repeat(64)
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "subdir/model-Q4_K_M.gguf", 1024L, digest) == null,
        "valid pinned GGUF request accepted"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, "main", "model.gguf", 1024L, digest) != null,
        "mutable branch reference rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "../model.gguf", 1024L, digest) != null,
        "path traversal rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "dir/%2e%2e/model.gguf", 1024L, digest) != null,
        "percent-encoded path separators rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "dir\\model.gguf", 1024L, digest) != null,
        "backslash path rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "model.txt", 1024L, digest) != null,
        "non-GGUF file rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(
            repo, revision, "models/bad" + 0.toChar() + ".gguf", 1024L, digest
        ) != null,
        "control characters rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "model.gguf", 0L, digest) != null,
        "empty model metadata rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "model.gguf", 1024L, "bad") != null,
        "malformed hub SHA-256 rejected"
    )
    expect(
        ModelDownloadRequestPolicy.validationError(repo, revision, "model.gguf", -1L, null) == null,
        "unknown size without hash remains explicitly supported"
    )
    expect(
        ModelDownloadRequestPolicy.validationError("../owner/model", revision, "model.gguf", 1024L, digest) != null,
        "invalid repository identifier rejected"
    )
    expect(
        ModelDownloadRequestPolicy.revisionTag(revision) == "chatplus-revision:$revision",
        "revision tag contains the pinned commit"
    )
    expect(
        ModelDownloadRequestPolicy.revisionTag(revision.uppercase()) == "chatplus-revision:$revision",
        "revision tag is case-insensitive"
    )
    var mutableTagRejected = false
    try {
        ModelDownloadRequestPolicy.revisionTag("main")
    } catch (_: IllegalArgumentException) {
        mutableTagRejected = true
    }
    expect(mutableTagRejected, "mutable revision cannot become a WorkManager tag")
    println("Chat+ GGUF download request policy smoke checks: PASS ($checks assertions)")
}
