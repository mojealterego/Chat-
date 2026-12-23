package io.github.mojealterego.chatplus.domain.chat

fun main() {
    var state = ChatUiState()
    state = ChatReducer.reduce(state, ChatEvent.DraftChanged("offline draft"))
    check(state.phase == ChatPhase.READY)
    state = ChatReducer.reduce(state, ChatEvent.SubmitRequested)
    check(state.phase == ChatPhase.ERROR)
    check(state.draft == "offline draft")
    check(!state.providerConnected)
    state = ChatReducer.reduce(state, ChatEvent.ProviderConnected)
    check(state.phase == ChatPhase.READY)
    state = ChatReducer.reduce(state, ChatEvent.SubmitRequested)
    check(state.phase == ChatPhase.LOADING)
    state = ChatReducer.reduce(state, ChatEvent.ResponseReceived("  answer  "))
    check(state.phase == ChatPhase.SUCCESS)
    check(state.response == "answer")
    check(state.draft.isEmpty())
    println("ChatUiState smoke checks: PASS")
}
