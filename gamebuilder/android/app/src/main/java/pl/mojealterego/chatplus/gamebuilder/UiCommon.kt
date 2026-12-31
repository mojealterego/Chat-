package pl.mojealterego.chatplus.gamebuilder

/**
 * Dostepnosc: kazdy przycisk ekranow idzie przez wrapper z celem
 * dotykowym min. 48 dp i opcjonalnym contentDescription dla
 * TalkBack (audyt: chatcore/accessibility.py, docs/DOSTEPNOSC-I-JEZYK.md).
 * Surowe Button/OutlinedButton tylko wewnatrz wrapperow.
 */
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.Typography
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

@Composable
internal fun A11yButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
    enabled: Boolean = true,
    content: @Composable () -> Unit
) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier
            .heightIn(min = 48.dp)
            .then(if (contentDescription != null)
                Modifier.semantics { this.contentDescription = contentDescription }
                else Modifier),
        content = content
    )
}

@Composable
internal fun A11yOutlinedButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
    enabled: Boolean = true,
    content: @Composable () -> Unit
) {
    OutlinedButton(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier
            .heightIn(min = 48.dp)
            .then(if (contentDescription != null)
                Modifier.semantics { this.contentDescription = contentDescription }
                else Modifier),
        content = content
    )
}

/** Skala tekstu z Ustawien, dokladana do systemowej skali czcionki. */
internal fun scaledTypography(scale: Float): Typography {
    val base = Typography()
    return base.copy(
        headlineMedium = base.headlineMedium.copy(
            fontSize = base.headlineMedium.fontSize * scale),
        titleLarge = base.titleLarge.copy(
            fontSize = base.titleLarge.fontSize * scale),
        titleMedium = base.titleMedium.copy(
            fontSize = base.titleMedium.fontSize * scale),
        bodyLarge = base.bodyLarge.copy(
            fontSize = base.bodyLarge.fontSize * scale),
        bodyMedium = base.bodyMedium.copy(
            fontSize = base.bodyMedium.fontSize * scale),
        bodySmall = base.bodySmall.copy(
            fontSize = base.bodySmall.fontSize * scale)
    )
}

/**
 * Punkt 2 planu MVP: szkielet aplikacji.
 * Ekran Game Buildera: lista projektow i podglad JSON IR
 * przykladowego projektu (assets/mala-gra-2d.json, ten sam plik co
 * gamebuilder/examples/). Edytor no-code, lokalny LLM i eksport
 * Godot dochodza w kolejnych punktach planu.
 */
@Composable
internal fun ModuleScreen(content: @Composable () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) { content() }
}

@Composable
internal fun InfoCard(title: String, lines: List<String>) {
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            lines.forEach { Text("- $it") }
        }
    }
}

@Composable
internal fun OperationListCard(
    title: String,
    intro: String,
    groups: List<Pair<String, List<String>>>
) {
    var selected by remember { mutableStateOf(groups.first().first) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(intro)
            Row(modifier = Modifier.horizontalScroll(rememberScrollState())) {
                groups.forEach { (name, _) ->
                    if (name == selected) {
                        A11yButton(onClick = { selected = name }) { Text(name) }
                    } else {
                        A11yOutlinedButton(onClick = { selected = name }) {
                            Text(name)
                        }
                    }
                }
            }
            groups.first { it.first == selected }.second.forEach { op ->
                Text("- $op")
            }
        }
    }
}
@Composable
internal fun ChoiceRow(
    language: String,
    label: String,
    options: List<String>,
    selected: String,
    onSelect: (String) -> Unit
) {
    Text(label, style = MaterialTheme.typography.titleSmall)
    Row(modifier = Modifier.padding(vertical = 4.dp)) {
        options.forEach { option ->
            if (option == selected) {
                A11yButton(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp),
                    contentDescription = tr(language, "a11y.wybor_wybrany",
                        "nazwa" to label, "opcja" to option)) {
                    Text(option) }
            } else {
                A11yOutlinedButton(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp)) { Text(option) }
            }
        }
    }
}
