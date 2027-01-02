package io.github.mojealterego.chatplus.domain.inference

enum class InferenceBackend { CPU, VULKAN }

data class BackendSelection(val backend: InferenceBackend, val reason: String)

object InferenceBackendPolicy {
    fun select(requested: InferenceBackend, vulkanAvailable: Boolean): BackendSelection =
        if (requested == InferenceBackend.VULKAN && vulkanAvailable) {
            BackendSelection(InferenceBackend.VULKAN, "Vulkan backend selected.")
        } else {
            BackendSelection(InferenceBackend.CPU, "CPU fallback selected safely.")
        }
}
