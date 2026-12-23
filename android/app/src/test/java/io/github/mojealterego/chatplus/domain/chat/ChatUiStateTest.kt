package io.github.mojealterego.chatplus.domain.chat

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ChatUiStateTest {
    @Test
    fun blankDraftCannotBeSubmitted() {
        val result = ChatReducer.reduce(ChatUiState(), ChatEvent.SubmitRequested)
        assertEquals(ChatPhase.EMPTY, result.phase)
        assertNull(result.message)
    }

    @Test
    fun submissionWithoutProviderRetainsDraftAndShowsError() {
        val ready = ChatReducer.reduce(ChatUiState(), ChatEvent.DraftChanged("Keep this draft"))
        val result = ChatReducer.reduce(ready, ChatEvent.SubmitRequested)
        assertEquals(ChatPhase.ERROR, result.phase)
        assertEquals("Keep this draft", result.draft)
        assertFalse(result.providerConnected)
        assertTrue(result.message!!.contains("Connect an AI provider"))
    }

    @Test
    fun connectingProviderReturnsDraftToReady() {
        val editing = ChatReducer.reduce(ChatUiState(), ChatEvent.DraftChanged("Prompt"))
        val result = ChatReducer.reduce(editing, ChatEvent.ProviderConnected)
        assertEquals(ChatPhase.READY, result.phase)
        assertTrue(result.providerConnected)
        assertNull(result.message)
    }

    @Test
    fun submitWithProviderMovesToLoading() {
        val editing = ChatReducer.reduce(ChatUiState(), ChatEvent.DraftChanged("Prompt"))
        val connected = ChatReducer.reduce(editing, ChatEvent.ProviderConnected)
        val result = ChatReducer.reduce(connected, ChatEvent.SubmitRequested)
        assertEquals(ChatPhase.LOADING, result.phase)
        assertEquals("Prompt", result.draft)
    }

    @Test
    fun responseIsAcceptedOnlyWhileLoading() {
        val initial = ChatUiState(draft = "Prompt", phase = ChatPhase.READY, providerConnected = true)
        val ignored = ChatReducer.reduce(initial, ChatEvent.ResponseReceived("Answer"))
        assertEquals(initial, ignored)

        val loading = ChatReducer.reduce(initial, ChatEvent.SubmitRequested)
        val result = ChatReducer.reduce(loading, ChatEvent.ResponseReceived("  Answer  "))
        assertEquals(ChatPhase.SUCCESS, result.phase)
        assertEquals("Answer", result.response)
        assertEquals("", result.draft)
    }

    @Test
    fun emptyProviderResponseBecomesError() {
        val loading = ChatUiState(draft = "Prompt", phase = ChatPhase.LOADING, providerConnected = true)
        val result = ChatReducer.reduce(loading, ChatEvent.ResponseReceived("  "))
        assertEquals(ChatPhase.ERROR, result.phase)
        assertEquals("Prompt", result.draft)
        assertNull(result.response)
    }

    @Test
    fun requestFailureRetainsDraftAndBoundsMessage() {
        val loading = ChatUiState(draft = "Prompt", phase = ChatPhase.LOADING, providerConnected = true)
        val result = ChatReducer.reduce(loading, ChatEvent.RequestFailed("x".repeat(500)))
        assertEquals(ChatPhase.ERROR, result.phase)
        assertEquals("Prompt", result.draft)
        assertEquals(240, result.message!!.length)
    }

    @Test
    fun staleFailureCannotReplaceReadyState() {
        val ready = ChatUiState(
            draft = "Newer draft",
            phase = ChatPhase.READY,
            providerConnected = true
        )
        val result = ChatReducer.reduce(ready, ChatEvent.RequestFailed("Late failure"))
        assertEquals(ready, result)
    }

    @Test
    fun retryRequiresProviderAndRetainsDraft() {
        val failed = ChatUiState(draft = "Prompt", phase = ChatPhase.ERROR)
        val blocked = ChatReducer.reduce(failed, ChatEvent.RetryRequested)
        assertEquals(ChatPhase.ERROR, blocked.phase)
        assertEquals("Prompt", blocked.draft)

        val connected = failed.copy(providerConnected = true)
        val retried = ChatReducer.reduce(connected, ChatEvent.RetryRequested)
        assertEquals(ChatPhase.READY, retried.phase)
        assertEquals("Prompt", retried.draft)
        assertNull(retried.message)
    }

    @Test
    fun disconnectMovesPendingDraftToError() {
        val state = ChatUiState(draft = "Keep", phase = ChatPhase.LOADING, providerConnected = true)
        val result = ChatReducer.reduce(state, ChatEvent.ProviderDisconnected)
        assertEquals(ChatPhase.ERROR, result.phase)
        assertEquals("Keep", result.draft)
        assertFalse(result.providerConnected)
    }

    @Test
    fun clearConversationPreservesProviderStatus() {
        val state = ChatUiState(
            draft = "Prompt", phase = ChatPhase.SUCCESS,
            response = "Answer", providerConnected = true
        )
        val result = ChatReducer.reduce(state, ChatEvent.ClearConversation)
        assertEquals(ChatUiState(providerConnected = true), result)
    }
}
