package io.github.mojealterego.chatplus.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val ChatPlusColors = darkColorScheme(
    primary = Color(0xFF65E6C6),
    onPrimary = Color(0xFF071A17),
    secondary = Color(0xFF9B8CFF),
    onSecondary = Color(0xFF15102B),
    background = Color(0xFF0B1020),
    onBackground = Color(0xFFF7F9FC),
    surface = Color(0xFF111A2E),
    onSurface = Color(0xFFF7F9FC),
    surfaceVariant = Color(0xFF1B2740),
    onSurfaceVariant = Color(0xFFB5C0D2),
    error = Color(0xFFFF8B8B)
)

@Composable
fun ChatPlusTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = ChatPlusColors,
        content = content
    )
}
