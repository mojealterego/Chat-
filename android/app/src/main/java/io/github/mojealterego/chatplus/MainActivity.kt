package io.github.mojealterego.chatplus

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import io.github.mojealterego.chatplus.ui.ChatPlusHome
import io.github.mojealterego.chatplus.ui.LocalModelsScreen
import io.github.mojealterego.chatplus.ui.theme.ChatPlusTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ChatPlusTheme {
                var showLocalModels by rememberSaveable { mutableStateOf(false) }
                if (showLocalModels) {
                    LocalModelsScreen(onBack = { showLocalModels = false })
                } else {
                    ChatPlusHome(onOpenLocalModels = { showLocalModels = true })
                }
            }
        }
    }
}
