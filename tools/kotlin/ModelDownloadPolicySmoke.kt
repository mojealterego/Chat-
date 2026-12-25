package io.github.mojealterego.chatplus.domain.model

fun main() {
    var checks = 0
    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/8192") ==
            ResumeDecision.Append(4096L, 4096L, 8192L),
        "valid range exposes response length and total resource size"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/*") ==
            ResumeDecision.Append(4096L, 4096L, null),
        "unknown total is explicitly represented"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "Bytes 4096-8191/8192") ==
            ResumeDecision.Append(4096L, 4096L, 8192L),
        "HTTP range unit is matched case-insensitively"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 200, null) == ResumeDecision.Restart,
        "ignored range triggers safe restart"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 416, null) is ResumeDecision.Reject,
        "unsatisfiable saved range is rejected so the worker can discard it"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 0-8191/8192") is ResumeDecision.Reject,
        "mismatched range start is rejected"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/8191") is ResumeDecision.Reject,
        "range beyond declared total is rejected"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-8191/8192extra") is ResumeDecision.Reject,
        "trailing range data is rejected"
    )
    expect(
        ModelDownloadPolicy.decideResume(4096L, 206, "bytes 4096-4095/8192") is ResumeDecision.Reject,
        "descending byte range is rejected"
    )
    expect(
        ModelDownloadPolicy.decideResume(0L, 206, "bytes 0-9223372036854775807/*") is ResumeDecision.Reject,
        "overflowing range length is rejected"
    )
    expect(
        ModelDownloadPolicy.decideResume(0L, 200, null) == ResumeDecision.Append(0L),
        "fresh full response accepted"
    )
    expect(
        ModelDownloadPolicy.hasEnoughStorage(4096L, 8192L, 4096L),
        "storage check accounts for already downloaded bytes"
    )
    expect(
        !ModelDownloadPolicy.hasEnoughStorage(4095L, 8192L, 4096L),
        "insufficient storage rejected"
    )
    expect(ModelDownloadPolicy.isExpectedSize(1024L, 1024L), "exact file size accepted")
    expect(!ModelDownloadPolicy.isExpectedSize(1024L, 1023L), "wrong file size rejected")

    val hash = "a".repeat(64)
    expect(
        ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, hash, hash),
        "installed model is reusable with exact hash and size"
    )
    expect(
        ModelDownloadPolicy.canReuseInstalledModel(true, -1L, 1024L, hash, hash),
        "installed model is reusable with exact hash when Hub size is unknown"
    )
    expect(
        !ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, null, null),
        "size-only cache hit is rejected"
    )
    expect(
        !ModelDownloadPolicy.canReuseInstalledModel(true, 1024L, 1024L, hash, "b".repeat(64)),
        "installed model content hash mismatch is rejected"
    )
    expect(
        !ModelDownloadPolicy.canReuseInstalledModel(true, 2048L, 1024L, hash, hash),
        "installed model size mismatch is rejected"
    )
    expect(
        !ModelDownloadPolicy.canReuseInstalledModel(false, 1024L, 1024L, hash, hash),
        "non-regular installed destination is rejected"
    )
    expect(
        !ModelDownloadPolicy.canReuseInstalledModel(true, -2L, 1024L, hash, hash),
        "invalid expected model size is rejected"
    )

    println("Chat+ GGUF download policy smoke checks: PASS ($checks assertions)")
}
