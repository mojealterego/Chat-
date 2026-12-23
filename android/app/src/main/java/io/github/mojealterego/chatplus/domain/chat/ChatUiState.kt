package io.github.mojealterego.chatplus.domain.chat

enum class ChatPhase {
    EMPTY,
    READY,
    LOADING,
    SUCCESS,
    ERROR
}

data class ChatUiState(
    val draft: String = "",
    val phase: ChatPhase = ChatPhase.EMPTY,
    val message: String? = null,
    val response: String? = null,
    val providerConnected: Boolean = false
)

sealed interface ChatEvent {
    data class DraftChanged(val value: String) : ChatEvent
    data object ProviderConnected : ChatEvent
    data object ProviderDisconnected : ChatEvent
    data object SubmitRequested : ChatEvent
    data class ResponseReceived(val content: String) : ChatEvent
    data class RequestFailed(val reason: String) : ChatEvent
    data object RetryRequested : ChatEvent
    data object ClearConversation : ChatEvent
}

object ChatReducer {
    private const val MAX_ERROR_LENGTH = 240

    fun reduce(state: ChatUiState, event: ChatEvent): ChatUiState =
        when (event) {
            is ChatEvent.DraftChanged -> state.copy(
                draft = event.value,
                phase = if (event.value.isBlank()) ChatPhase.EMPTY else ChatPhase.READY,
                message = null,
                response = null
            )

            ChatEvent.ProviderConnected -> state.copy(
                providerConnected = true,
                phase = if (state.draft.isBlank()) ChatPhase.EMPTY else ChatPhase.READY,
                message = null
            )

            ChatEvent.ProviderDisconnected -> state.copy(
                providerConnected = false,
                phase = if (state.draft.isBlank()) ChatPhase.EMPTY else ChatPhase.ERROR,
                message = if (state.draft.isBlank()) null else
                    "The provider disconnected. Your draft is retained."
            )

            ChatEvent.SubmitRequested -> when {
                state.draft.isBlank() -> state.copy(
                    phase = ChatPhase.EMPTY,
                    message = null,
                    response = null
                )
                !state.providerConnected -> state.copy(
                    phase = ChatPhase.ERROR,
                    message = "Connect an AI provider before sending. Your draft is retained.",
                    response = null
                )
                else -> state.copy(
                    phase = ChatPhase.LOADING,
                    message = null,
                    response = null
                )
            }

            is ChatEvent.ResponseReceived -> {
                if (state.phase != ChatPhase.LOADING) {
                    state
                } else {
                    val response = event.content.trim()
                    if (response.isEmpty()) {
                        state.copy(
                            phase = ChatPhase.ERROR,
                            message = "The provider returned an empty response.",
                            response = null
                        )
                    } else {
                        state.copy(
                            draft = "",
                            phase = ChatPhase.SUCCESS,
                            message = null,
                            response = response
                        )
                    }
                }
            }

            is ChatEvent.RequestFailed -> {
                if (state.phase != ChatPhase.LOADING) {
                    state
                } else {
                    state.copy(
                        phase = ChatPhase.ERROR,
                        message = event.reason.trim().take(MAX_ERROR_LENGTH)
                            .ifBlank { "The request failed. Try again." },
                        response = null
                    )
                }
            }

            ChatEvent.RetryRequested -> when {
                state.draft.isBlank() -> state.copy(
                    phase = ChatPhase.EMPTY,
                    message = null,
                    response = null
                )
                !state.providerConnected -> state.copy(
                    phase = ChatPhase.ERROR,
                    message = "Connect an AI provider before retrying. Your draft is retained.",
                    response = null
                )
                else -> state.copy(
                    phase = ChatPhase.READY,
                    message = null,
                    response = null
                )
            }

            ChatEvent.ClearConversation -> ChatUiState(
                providerConnected = state.providerConnected
            )
        }
}
