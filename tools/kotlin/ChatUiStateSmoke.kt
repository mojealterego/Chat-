package io.github.mojealterego.chatplus.domain.chat

fun main() {
    var checks = 0

    fun expect(condition: Boolean, label: String) {
        check(condition) { label }
        checks += 1
    }

    val blank = ChatReducer.reduce(ChatUiState(), ChatEvent.SubmitRequested)
    expect(blank.phase == ChatPhase.EMPTY, "blank submit must remain empty")

    var state = ChatReducer.reduce(ChatUiState(), ChatEvent.DraftChanged("offline draft"))
    expect(state.phase == ChatPhase.READY, "non-empty draft must be ready")

    state = ChatReducer.reduce(state, ChatEvent.SubmitRequested)
    expect(state.phase == ChatPhase.ERROR, "submit without provider must fail visibly")
    expect(state.draft == "offline draft", "blocked submit must retain draft")

    val staleResponse = ChatReducer.reduce(state, ChatEvent.ResponseReceived("stale"))
    expect(staleResponse == state, "stale response must be ignored")
    val staleFailure = ChatReducer.reduce(state, ChatEvent.RequestFailed("stale"))
    expect(staleFailure == state, "stale failure must be ignored")

    state = ChatReducer.reduce(state, ChatEvent.ProviderConnected)
    expect(state.phase == ChatPhase.READY && state.providerConnected, "provider connect transition")

    state = ChatReducer.reduce(state, ChatEvent.SubmitRequested)
    expect(state.phase == ChatPhase.LOADING, "connected submit must load")

    val emptyResponse = ChatReducer.reduce(state, ChatEvent.ResponseReceived("  "))
    expect(emptyResponse.phase == ChatPhase.ERROR, "empty provider response must fail")
    expect(emptyResponse.draft == "offline draft", "empty response must retain draft")

    val failed = ChatReducer.reduce(state, ChatEvent.RequestFailed("x".repeat(500)))
    expect(failed.phase == ChatPhase.ERROR, "request failure must enter error")
    expect(failed.message?.length == 240, "error message must be bounded")
    expect(failed.draft == "offline draft", "request failure must retain draft")

    state = ChatReducer.reduce(state, ChatEvent.ResponseReceived("  answer  "))
    expect(state.phase == ChatPhase.SUCCESS, "valid response must succeed")
    expect(state.response == "answer" && state.draft.isEmpty(), "success must normalize response and clear draft")

    val disconnected = ChatReducer.reduce(
        ChatUiState(draft = "keep", phase = ChatPhase.LOADING, providerConnected = true),
        ChatEvent.ProviderDisconnected
    )
    expect(disconnected.phase == ChatPhase.ERROR && disconnected.draft == "keep", "disconnect must retain pending draft")

    val retryBlocked = ChatReducer.reduce(
        ChatUiState(draft = "retry me", phase = ChatPhase.ERROR),
        ChatEvent.RetryRequested
    )
    expect(retryBlocked.phase == ChatPhase.ERROR, "retry without provider must remain blocked")

    val retryReady = ChatReducer.reduce(
        ChatUiState(draft = "retry me", phase = ChatPhase.ERROR, providerConnected = true),
        ChatEvent.RetryRequested
    )
    expect(retryReady.phase == ChatPhase.READY, "retry with provider must return to ready")

    val cleared = ChatReducer.reduce(
        ChatUiState(draft = "old", phase = ChatPhase.SUCCESS, providerConnected = true),
        ChatEvent.ClearConversation
    )
    expect(cleared == ChatUiState(providerConnected = true), "clear must preserve provider status")

    println("ChatUiState smoke checks: PASS ($checks assertions)")
}
