package io.github.mojealterego.chatplus.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import io.github.mojealterego.chatplus.R
import io.github.mojealterego.chatplus.domain.chat.ChatEvent
import io.github.mojealterego.chatplus.domain.chat.ChatPhase
import io.github.mojealterego.chatplus.domain.chat.ChatReducer
import io.github.mojealterego.chatplus.domain.chat.ChatUiState

private const val SAVED_STATE_VERSION = "1"

private val ChatUiStateSaver = listSaver<ChatUiState, String>(
    save = {
        listOf(
            SAVED_STATE_VERSION,
            it.draft,
            it.phase.name,
            it.message.orEmpty(),
            it.response.orEmpty(),
            it.providerConnected.toString()
        )
    },
    restore = { saved ->
        val version = saved.getOrNull(0)
        if (version != SAVED_STATE_VERSION) {
            ChatUiState()
        } else {
            val restoredPhase = saved.getOrNull(2)
                ?.let { runCatching { ChatPhase.valueOf(it) }.getOrNull() }
                ?: ChatPhase.EMPTY
            val draft = saved.getOrNull(1).orEmpty()
            val wasLoading = restoredPhase == ChatPhase.LOADING

            ChatUiState(
                draft = draft,
                phase = if (wasLoading) ChatPhase.ERROR else restoredPhase,
                message = if (wasLoading) {
                    "The previous request ended when the app was closed. Your draft is retained."
                } else {
                    saved.getOrNull(3)?.ifBlank { null }
                },
                response = saved.getOrNull(4)?.ifBlank { null },
                providerConnected = saved.getOrNull(5)?.toBooleanStrictOrNull() ?: false
            )
        }
    }
)

@Composable
fun ChatPlusHome() {
    var state by rememberSaveable(stateSaver = ChatUiStateSaver) {
        mutableStateOf(ChatUiState())
    }

    Scaffold(containerColor = MaterialTheme.colorScheme.background) { contentPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .verticalScroll(rememberScrollState())
                .padding(contentPadding)
                .padding(horizontal = 22.dp, vertical = 24.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Chat+",
                    style = MaterialTheme.typography.headlineLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
                Surface(
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    shape = RoundedCornerShape(100.dp)
                ) {
                    Text(
                        text = stringResource(R.string.workspace_control_label),
                        modifier = Modifier.padding(horizontal = 14.dp, vertical = 8.dp),
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            Text(
                text = stringResource(R.string.brand_tagline),
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(24.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surface
                )
            ) {
                Column(modifier = Modifier.padding(22.dp)) {
                    Text(
                        text = stringResource(R.string.welcome_title),
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.SemiBold
                    )
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = stringResource(R.string.welcome_body),
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(20.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Text(
                        text = stringResource(R.string.offline_title),
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold
                    )
                    Spacer(Modifier.height(6.dp))
                    Text(
                        text = stringResource(R.string.offline_body),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            OutlinedTextField(
                value = state.draft,
                onValueChange = { value ->
                    state = ChatReducer.reduce(state, ChatEvent.DraftChanged(value))
                },
                modifier = Modifier.fillMaxWidth(),
                label = { Text(stringResource(R.string.composer_hint)) },
                minLines = 3,
                maxLines = 8,
                shape = RoundedCornerShape(18.dp)
            )

            Button(
                onClick = {
                    state = ChatReducer.reduce(state, ChatEvent.SubmitRequested)
                },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.primary
                ),
                shape = RoundedCornerShape(16.dp)
            ) {
                Text(
                    text = stringResource(R.string.send),
                    color = MaterialTheme.colorScheme.onPrimary,
                    fontWeight = FontWeight.SemiBold
                )
            }

            when (state.phase) {
                ChatPhase.EMPTY, ChatPhase.READY -> Unit
                ChatPhase.LOADING -> StatusPanel(stringResource(R.string.assistant_thinking))
                ChatPhase.SUCCESS -> state.response?.let { StatusPanel(it) }
                ChatPhase.ERROR -> StatusPanel(
                    state.message ?: stringResource(R.string.network_error),
                    isError = true
                )
            }

            Spacer(Modifier.height(8.dp))
        }
    }
}

@Composable
private fun StatusPanel(text: String, isError: Boolean = false) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isError) {
                MaterialTheme.colorScheme.error.copy(alpha = 0.12f)
            } else {
                MaterialTheme.colorScheme.surface
            }
        )
    ) {
        Text(
            text = text,
            modifier = Modifier.padding(18.dp),
            color = if (isError) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface,
            style = MaterialTheme.typography.bodyMedium
        )
    }
}
