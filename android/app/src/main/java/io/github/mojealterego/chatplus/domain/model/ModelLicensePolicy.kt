package io.github.mojealterego.chatplus.domain.model

data class ModelLicenseDecision(val allowed: Boolean, val reason: String)

object ModelLicensePolicy {
    fun decide(
        licenseId: String?,
        gated: Boolean,
        privateRepository: Boolean,
        accepted: Boolean,
        tokenPresent: Boolean
    ): ModelLicenseDecision {
        if (licenseId.isNullOrBlank()) return ModelLicenseDecision(false, "License identifier is missing.")
        if ((gated || privateRepository) && !accepted) return ModelLicenseDecision(false, "Terms must be accepted before gated/private access.")
        if (privateRepository && !tokenPresent) return ModelLicenseDecision(false, "A user-provided Hugging Face token is required.")
        return ModelLicenseDecision(true, "Model access is permitted by the recorded license decision.")
    }
}
