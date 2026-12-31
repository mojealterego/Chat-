package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import org.json.JSONObject

/**
 * Karta MCP: rejestr 31 serwerow z mapy integracji, mock offline
 * i bramka zgody czlowieka przed narzedziem platnym/wysylka
 * (fail-closed, lustro chatcore/mcp.py).
 */
@Composable
internal fun McpCard(language: String) {
    var consent by remember { mutableStateOf(false) }
    var result by remember { mutableStateOf("") }
    val client = remember {
        McpClient(MockMcpTransport()) { consent }
    }
    val tools = remember { runCatching { client.listTools() }
        .getOrDefault(emptyList()) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.mcp.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(tr(language, "karta.mcp.intro"))
            Text(tr(language, "karta.mcp.serwery")
                .replace("{liczba}", MCP_SERVER_REGISTRY.size.toString()))
            (1..4).forEach { fala ->
                val entries = MCP_SERVER_REGISTRY.filter { it.fala == fala }
                if (entries.isNotEmpty()) {
                    Text(tr(language, "karta.mcp.fala")
                        .replace("{fala}", fala.toString())
                        .replace("{liczba}", entries.size.toString()))
                    entries.forEach { e ->
                        Text("- #${e.nr} ${e.repo} (prio ${e.prio}, " +
                            "${e.licencja}, ${e.status})")
                    }
                }
            }
            Text(tr(language, "karta.mcp.mock"))
            tools.forEach { tool ->
                Row {
                    A11yOutlinedButton(onClick = {
                        result = try {
                            client.callTool(tool.name, JSONObject()
                                .put("text", "Chat+")
                                .put("amount", "10"))
                        } catch (e: McpException) {
                            tr(language, "karta.mcp.zablokowane") +
                                " (${e.message})"
                        }
                    }) {
                        Text(tool.name + " [" + tr(language,
                            when (tool.risk) {
                                McpToolRisk.LOKALNE ->
                                    "karta.mcp.ryzyko.lokalne"
                                McpToolRisk.WYSYLKA ->
                                    "karta.mcp.ryzyko.wysylka"
                                McpToolRisk.PLATNE ->
                                    "karta.mcp.ryzyko.platne"
                            }) + "]")
                    }
                }
            }
            A11yButton(onClick = { consent = !consent }) {
                Text(tr(language, if (consent) "karta.mcp.zgoda_tak"
                    else "karta.mcp.zgoda_nie"))
            }
            if (result.isNotEmpty()) Text(result)
            Text(tr(language, "karta.mcp.stopka"))
        }
    }
}
