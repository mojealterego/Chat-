package io.github.mojealterego.chatplus.domain.model

private val manifestSha256 = Regex("^[a-f0-9]{64}$")

data class ModelManifest(
    val repository: String,
    val revisionSha: String,
    val filePath: String,
    val quantization: String,
    val sizeBytes: Long,
    val lfsSha256: String?,
    val sha256: String,
    val licenseId: String,
    val gated: Boolean,
    val privateRepository: Boolean,
    val licenseAccepted: Boolean,
    val downloadedAtEpochSeconds: Long
) {
    init {
        require(HfRepoId.isValid(repository)) { "Invalid Hugging Face repository." }
        require(revisionSha.matches(Regex("[a-fA-F0-9]{40}"))) { "Revision must be a full commit SHA." }
        require(filePath.endsWith(".gguf", ignoreCase = true) && !filePath.contains("..")) { "Invalid GGUF path." }
        require(sizeBytes > 0L && sha256.matches(manifestSha256)) { "Invalid model identity." }
        require(lfsSha256 == null || lfsSha256.matches(manifestSha256)) { "Invalid LFS SHA-256." }
        require(licenseId.isNotBlank()) { "License is required." }
        require(!gated && !privateRepository || licenseAccepted) { "Gated/private model requires accepted license." }
        require(downloadedAtEpochSeconds >= 0L) { "Invalid download timestamp." }
    }
}
