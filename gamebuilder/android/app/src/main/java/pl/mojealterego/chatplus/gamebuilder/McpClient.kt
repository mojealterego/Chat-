package pl.mojealterego.chatplus.gamebuilder

import org.json.JSONArray
import org.json.JSONObject

/**
 * Klient MCP (JSON-RPC 2.0) — lustro chatcore/mcp.py.
 * Transport wstrzykiwany: stdio/HTTP na urzadzeniu, mock offline.
 * Narzedzia platne/wysylkowe wymagaja zgody czlowieka (fail-closed):
 * bez confirm zwracajacego true wywolanie nie wychodzi z klienta.
 */
internal enum class McpToolRisk { LOKALNE, WYSYLKA, PLATNE }

internal data class McpTool(
    val name: String,
    val description: String,
    val readOnlyHint: Boolean? = null,
    val destructiveHint: Boolean = false,
    val openWorldHint: Boolean = false
) {
    val risk: McpToolRisk
        get() {
            if (readOnlyHint == true) return McpToolRisk.LOKALNE
            val text = (name + " " + description).lowercase()
            if (PAID_KEYWORDS.any { it in text }) return McpToolRisk.PLATNE
            if (SEND_KEYWORDS.any { it in text }) return McpToolRisk.WYSYLKA
            if (destructiveHint || openWorldHint) return McpToolRisk.WYSYLKA
            return McpToolRisk.LOKALNE
        }
    val requiresConsent: Boolean get() = risk != McpToolRisk.LOKALNE

    companion object {
        val PAID_KEYWORDS = listOf(
            "pay", "payment", "purchase", "buy", "platn", "kup",
            "invoice", "checkout", "billing"
        )
        val SEND_KEYWORDS = listOf(
            "send", "submit", "sms", "email", "mail", "message",
            "wyslij", "wiadomosc", "post", "publish"
        )
    }
}

internal class McpException(val code: Int, message: String) :
    Exception("MCP $code: $message")

/** Transport: zadanie JSON-RPC -> odpowiedz JSON-RPC (tekst). */
internal fun interface McpTransport {
    fun rpc(requestJson: String): String
}

internal class McpClient(
    private val transport: McpTransport,
    private val confirm: ((McpTool) -> Boolean)? = null
) {
    private var nextId = 1
    var serverName: String? = null
        private set
    private var tools: Map<String, McpTool>? = null

    private fun rpc(method: String, params: JSONObject): JSONObject {
        val id = nextId++
        val request = JSONObject()
            .put("jsonrpc", "2.0").put("id", id)
            .put("method", method).put("params", params)
        val response = JSONObject(transport.rpc(request.toString()))
        if (response.optInt("id", -1) != id) {
            throw McpException(-32603, "odpowiedz bez zgodnego id")
        }
        if (response.has("error")) {
            val e = response.getJSONObject("error")
            throw McpException(e.optInt("code", -32603),
                e.optString("message", "blad"))
        }
        return response.optJSONObject("result") ?: JSONObject()
    }

    fun initialize(): String {
        val result = rpc("initialize", JSONObject()
            .put("protocolVersion", "2024-11-05")
            .put("capabilities", JSONObject())
            .put("clientInfo", JSONObject()
                .put("name", "Chat+").put("version", "0.1")))
        serverName = result.optJSONObject("serverInfo")
            ?.optString("name", "mcp")
        return serverName ?: "mcp"
    }

    fun listTools(): List<McpTool> {
        if (serverName == null) initialize()
        val arr: JSONArray = rpc("tools/list", JSONObject())
            .optJSONArray("tools") ?: JSONArray()
        val parsed = (0 until arr.length()).map { i ->
            val t = arr.getJSONObject(i)
            val ann = t.optJSONObject("annotations")
            McpTool(
                name = t.getString("name"),
                description = t.optString("description", ""),
                readOnlyHint = if (ann?.has("readOnlyHint") == true)
                    ann.getBoolean("readOnlyHint") else null,
                destructiveHint = ann?.optBoolean("destructiveHint") ?: false,
                openWorldHint = ann?.optBoolean("openWorldHint") ?: false
            )
        }
        tools = parsed.associateBy { it.name }
        return parsed
    }

    fun callTool(name: String, arguments: JSONObject): String {
        val known = tools ?: listTools().associateBy { it.name }
        val tool = known[name]
            ?: throw McpException(-32602, "nieznane narzedzie: $name")
        if (tool.requiresConsent && confirm?.invoke(tool) != true) {
            throw McpException(-32001,
                "narzedzie $name (${tool.risk}) wymaga zgody czlowieka")
        }
        val result = rpc("tools/call", JSONObject()
            .put("name", name).put("arguments", arguments))
        if (result.optBoolean("isError")) {
            throw McpException(-32000, "narzedzie $name zglosilo blad")
        }
        val content = result.optJSONArray("content")
        return if (content != null && content.length() > 0)
            content.getJSONObject(0).optString("text", "") else ""
    }
}

/** Deterministyczny mock serwera MCP (offline, 0 zl) — jak w Pythonie. */
internal class MockMcpTransport : McpTransport {
    private val tools = listOf(
        McpTool("echo", "Zwraca tekst (lokalne, read-only)",
            readOnlyHint = true),
        McpTool("send_message", "Wysyla wiadomosc (wymaga zgody)",
            openWorldHint = true),
        McpTool("pay_invoice", "Placi fakture (wymaga zgody)",
            destructiveHint = true)
    )

    override fun rpc(requestJson: String): String {
        val req = JSONObject(requestJson)
        val id = req.optInt("id")
        fun ok(result: JSONObject) = JSONObject()
            .put("jsonrpc", "2.0").put("id", id)
            .put("result", result).toString()
        fun err(code: Int, msg: String) = JSONObject()
            .put("jsonrpc", "2.0").put("id", id)
            .put("error", JSONObject().put("code", code)
                .put("message", msg)).toString()
        return when (req.optString("method")) {
            "initialize" -> ok(JSONObject()
                .put("protocolVersion", "2024-11-05")
                .put("serverInfo", JSONObject()
                    .put("name", "chatplus-mock").put("version", "0.1")))
            "tools/list" -> ok(JSONObject().put("tools", JSONArray(
                tools.map { t ->
                    JSONObject().put("name", t.name)
                        .put("description", t.description)
                        .put("annotations", JSONObject()
                            .put("readOnlyHint", t.readOnlyHint ?: false)
                            .put("destructiveHint", t.destructiveHint)
                            .put("openWorldHint", t.openWorldHint))
                })))
            "tools/call" -> {
                val params = req.optJSONObject("params") ?: JSONObject()
                val name = params.optString("name")
                val args = params.optJSONObject("arguments") ?: JSONObject()
                val text = when (name) {
                    "echo" -> args.optString("text", "")
                    "send_message" ->
                        "wyslano (mock): " + args.optString("text", "")
                    "pay_invoice" ->
                        "oplacono (mock): " + args.optString("amount", "0")
                    else -> return err(-32602, "nieznane narzedzie: $name")
                }
                ok(JSONObject().put("isError", false).put("content",
                    JSONArray().put(JSONObject().put("type", "text")
                        .put("text", text))))
            }
            else -> err(-32601, "nieznana metoda")
        }
    }
}

/** Wpis rejestru serwerow MCP z mapy integracji 235 (modul MCP). */
internal data class McpServerEntry(
    val nr: Int, val repo: String, val fala: Int, val prio: Int,
    val licencja: String, val status: String
)

/** 31 pozycji modulu MCP z docs/integracja-wszystkich.json. */
internal val MCP_SERVER_REGISTRY: List<McpServerEntry> = listOf(
        McpServerEntry(3, "OMEGA-MCP-Server", 1, 5, "brak (`private: true`)", "do wdrożenia"),
        McpServerEntry(18, "New-Math-Engine", 4, 1, "brak", "do wdrożenia"),
        McpServerEntry(38, "mobile-mcp", 2, 4, "Apache-2.0", "do wdrożenia"),
        McpServerEntry(46, "mcpo", 2, 4, "MIT (Open WebUI)", "do wdrożenia"),
        McpServerEntry(47, "mcp-server-phone", 4, 2, "MIT (VirtualSMS)", "referencja projektowa"),
        McpServerEntry(48, "MCP-Server-Eleven-Labs", 2, 4, "MIT (fotografandrzejmikulski-bit)", "do wdrożenia"),
        McpServerEntry(49, "mcp-server", 4, 2, "MIT (SMS SERVICES PTE. LTD.)", "referencja projektowa"),
        McpServerEntry(52, "localmind", 1, 5, "MIT (Abdul Momin Sakib)", "do wdrożenia"),
        McpServerEntry(62, "mcp-coding-agent", 2, 4, "**brak pliku LICENSE** (kod własny)", "do wdrożenia"),
        McpServerEntry(63, "mcp", 3, 3, "Apache-2.0 (IBM)", "referencja projektowa"),
        McpServerEntry(71, "agent", 1, 5, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(74, "engram", 1, 5, "NOASSERTION", "własna wersja do napisania"),
        McpServerEntry(83, "mcp-context-forge", 1, 5, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(84, "NewGPT", 1, 5, "brak/nieustalona", "do wdrożenia"),
        McpServerEntry(95, "Agent-Android", 2, 4, "brak/nieustalona", "do wdrożenia"),
        McpServerEntry(97, "Agent-God-Level-Omega", 2, 4, "brak/nieustalona", "do wdrożenia"),
        McpServerEntry(105, "awesome-mcp-servers", 2, 4, "MIT", "referencja projektowa"),
        McpServerEntry(112, "DesktopCommanderMCP", 2, 4, "MIT", "referencja projektowa"),
        McpServerEntry(116, "elevenlabs-mcp", 2, 4, "MIT", "referencja projektowa"),
        McpServerEntry(119, "ext-skills", 2, 4, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(121, "firecrawl-mcp-server", 2, 4, "MIT", "referencja projektowa"),
        McpServerEntry(122, "github-mcp-server", 2, 4, "MIT", "referencja projektowa"),
        McpServerEntry(132, "mcp-toolbox", 2, 4, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(142, "rust-sdk", 2, 4, "NOASSERTION", "własna wersja do napisania"),
        McpServerEntry(175, "chrome-devtools-mcp", 3, 3, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(178, "computer-use-linux", 3, 3, "MIT", "referencja projektowa"),
        McpServerEntry(183, "example-remote-server", 3, 3, "MIT", "referencja projektowa"),
        McpServerEntry(187, "gemini-notebook-mcp-cli", 3, 3, "MIT", "referencja projektowa"),
        McpServerEntry(188, "git-mcp", 3, 3, "Apache-2.0", "referencja projektowa"),
        McpServerEntry(203, "notebooklm-mcp", 3, 3, "MIT", "referencja projektowa"),
        McpServerEntry(225, "sugar-mcp", 3, 3, "MIT", "referencja projektowa"),)
