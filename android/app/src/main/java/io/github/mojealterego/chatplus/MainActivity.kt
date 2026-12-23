package io.github.mojealterego.chatplus

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import io.github.mojealterego.chatplus.ui.ChatPlusHome
import io.github.mojealterego.chatplus.ui.theme.ChatPlusTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ChatPlusTheme {
                ChatPlusHome()
            }
        }
    }
}
