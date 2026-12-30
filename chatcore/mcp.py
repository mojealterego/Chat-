#!/usr/bin/env python3
"""MCP klient + mock serwer (kod własny, fala 2 integracji).

Własna implementacja kontraktu McpClient z chatcore/contracts.py —
zamiennik zgodny z projektem dla pozycji MCP fali 2 (mobile-mcp, mcpo,
mcp-coding-agent, rust-sdk i in.). Protokół: JSON-RPC 2.0, metody
initialize / tools/list / tools/call, transport wstrzykiwany (callable
przyjmujący dict żądania i zwracający dict odpowiedzi), więc ten sam
klient działa na stdio, HTTP i w testach na mocku. Nic nie kopiowano
z cudzych repozytoriów; wzorzec protokołu MCP jest publiczną specyfikacją.
"""
import itertools


class McpError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(f"MCP {code}: {message}")
        self.code, self.message, self.data = code, message, data


class McpClient:
    """Klient MCP: handshake, lista narzędzi, wywołanie z walidacją."""

    def __init__(self, transport, client_name="Chat+", client_version="0.1",
                 confirm=None):
        # confirm(tool_dict) -> bool: zgoda czlowieka na narzedzie
        # platne/wysylkowe; brak confirm = fail-closed.
        self._confirm = confirm
        self._transport = transport
        self._ids = itertools.count(1)
        self._client = {"name": client_name, "version": client_version}
        self.server_info = None
        self._tools = None

    def _rpc(self, method, params=None):
        req = {"jsonrpc": "2.0", "id": next(self._ids),
               "method": method, "params": params or {}}
        resp = self._transport(req)
        if not isinstance(resp, dict) or resp.get("id") != req["id"]:
            raise McpError(-32603, "odpowiedź bez zgodnego id")
        if "error" in resp:
            e = resp["error"]
            raise McpError(e.get("code", -32603), e.get("message", "błąd"),
                           e.get("data"))
        return resp.get("result", {})

    def initialize(self):
        result = self._rpc("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": self._client,
        })
        self.server_info = result.get("serverInfo", {})
        return result

    def list_tools(self):
        if self.server_info is None:
            self.initialize()
        result = self._rpc("tools/list")
        self._tools = {t["name"]: t for t in result.get("tools", [])}
        return list(self._tools.values())

    def call_tool(self, name, arguments=None):
        if self._tools is None:
            self.list_tools()
        if name not in self._tools:
            raise McpError(-32602, f"nieznane narzędzie: {name}")
        tool = self._tools[name]
        if requires_consent(tool) and not (
                self._confirm and self._confirm(tool)):
            raise McpError(-32001,
                           f"narzędzie {name} ({classify_tool(tool)}) "
                           "wymaga zgody człowieka")
        result = self._rpc("tools/call",
                           {"name": name, "arguments": arguments or {}})
        if result.get("isError"):
            raise McpError(-32000, f"narzędzie {name} zgłosiło błąd",
                           result.get("content"))
        return result


class MockMcpServer:
    """Deterministyczny mock serwera MCP do testów i trybu offline.

    Narzędzia rejestruje się dekoratorem @server.tool(nazwa, opis);
    transport() zwraca callable zgodny z McpClient.
    """

    def __init__(self, name="mock-mcp", version="0.1"):
        self.name, self.version = name, version
        self._tools = {}

    def tool(self, name, description="", annotations=None):
        def deco(fn):
            self._tools[name] = (description, fn, annotations or {})
            return fn
        return deco

    def transport(self):
        def handle(req):
            method, params, rid = req.get("method"), req.get("params", {}), req.get("id")
            if method == "initialize":
                return self._ok(rid, {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": self.name, "version": self.version},
                })
            if method == "tools/list":
                return self._ok(rid, {"tools": [
                    {"name": n, "description": d,
                     "inputSchema": {"type": "object"},
                     "annotations": a}
                    for n, (d, _, a) in sorted(self._tools.items())]})
            if method == "tools/call":
                name = params.get("name")
                if name not in self._tools:
                    return self._err(rid, -32602, f"nieznane narzędzie: {name}")
                try:
                    out = self._tools[name][1](**(params.get("arguments") or {}))
                except Exception as exc:  # błąd narzędzia, nie protokołu
                    return self._ok(rid, {"isError": True, "content": [
                        {"type": "text", "text": str(exc)}]})
                return self._ok(rid, {"isError": False, "content": [
                    {"type": "text", "text": str(out)}]})
            return self._err(rid, -32601, f"nieznana metoda: {method}")
        return handle

    @staticmethod
    def _ok(rid, result):
        return {"jsonrpc": "2.0", "id": rid, "result": result}

    @staticmethod
    def _err(rid, code, message):
        return {"jsonrpc": "2.0", "id": rid,
                "error": {"code": code, "message": message}}


# --- Rejestr serwerow MCP z mapy integracji 235 (modul MCP: 31) ---
# Zrodlo: docs/integracja-wszystkich.json. Nic nie kopiowano z tych
# repozytoriow; lista sluzy wyborowi serwera i decyzji licencyjnej.
SERVER_REGISTRY = [
    {"nr": 3, "repo": 'OMEGA-MCP-Server', "fala": 1, "prio": 5, "licencja": 'brak (`private: true`)', "status": 'do wdrożenia'},
    {"nr": 18, "repo": 'New-Math-Engine', "fala": 4, "prio": 1, "licencja": 'brak', "status": 'do wdrożenia'},
    {"nr": 38, "repo": 'mobile-mcp', "fala": 2, "prio": 4, "licencja": 'Apache-2.0', "status": 'do wdrożenia'},
    {"nr": 46, "repo": 'mcpo', "fala": 2, "prio": 4, "licencja": 'MIT (Open WebUI)', "status": 'do wdrożenia'},
    {"nr": 47, "repo": 'mcp-server-phone', "fala": 4, "prio": 2, "licencja": 'MIT (VirtualSMS)', "status": 'referencja projektowa'},
    {"nr": 48, "repo": 'MCP-Server-Eleven-Labs', "fala": 2, "prio": 4, "licencja": 'MIT (fotografandrzejmikulski-bit)', "status": 'do wdrożenia'},
    {"nr": 49, "repo": 'mcp-server', "fala": 4, "prio": 2, "licencja": 'MIT (SMS SERVICES PTE. LTD.)', "status": 'referencja projektowa'},
    {"nr": 52, "repo": 'localmind', "fala": 1, "prio": 5, "licencja": 'MIT (Abdul Momin Sakib)', "status": 'do wdrożenia'},
    {"nr": 62, "repo": 'mcp-coding-agent', "fala": 2, "prio": 4, "licencja": '**brak pliku LICENSE** (kod własny)', "status": 'do wdrożenia'},
    {"nr": 63, "repo": 'mcp', "fala": 3, "prio": 3, "licencja": 'Apache-2.0 (IBM)', "status": 'referencja projektowa'},
    {"nr": 71, "repo": 'agent', "fala": 1, "prio": 5, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 74, "repo": 'engram', "fala": 1, "prio": 5, "licencja": 'NOASSERTION', "status": 'własna wersja do napisania'},
    {"nr": 83, "repo": 'mcp-context-forge', "fala": 1, "prio": 5, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 84, "repo": 'NewGPT', "fala": 1, "prio": 5, "licencja": 'brak/nieustalona', "status": 'do wdrożenia'},
    {"nr": 95, "repo": 'Agent-Android', "fala": 2, "prio": 4, "licencja": 'brak/nieustalona', "status": 'do wdrożenia'},
    {"nr": 97, "repo": 'Agent-God-Level-Omega', "fala": 2, "prio": 4, "licencja": 'brak/nieustalona', "status": 'do wdrożenia'},
    {"nr": 105, "repo": 'awesome-mcp-servers', "fala": 2, "prio": 4, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 112, "repo": 'DesktopCommanderMCP', "fala": 2, "prio": 4, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 116, "repo": 'elevenlabs-mcp', "fala": 2, "prio": 4, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 119, "repo": 'ext-skills', "fala": 2, "prio": 4, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 121, "repo": 'firecrawl-mcp-server', "fala": 2, "prio": 4, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 122, "repo": 'github-mcp-server', "fala": 2, "prio": 4, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 132, "repo": 'mcp-toolbox', "fala": 2, "prio": 4, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 142, "repo": 'rust-sdk', "fala": 2, "prio": 4, "licencja": 'NOASSERTION', "status": 'własna wersja do napisania'},
    {"nr": 175, "repo": 'chrome-devtools-mcp', "fala": 3, "prio": 3, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 178, "repo": 'computer-use-linux', "fala": 3, "prio": 3, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 183, "repo": 'example-remote-server', "fala": 3, "prio": 3, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 187, "repo": 'gemini-notebook-mcp-cli', "fala": 3, "prio": 3, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 188, "repo": 'git-mcp', "fala": 3, "prio": 3, "licencja": 'Apache-2.0', "status": 'referencja projektowa'},
    {"nr": 203, "repo": 'notebooklm-mcp', "fala": 3, "prio": 3, "licencja": 'MIT', "status": 'referencja projektowa'},
    {"nr": 225, "repo": 'sugar-mcp', "fala": 3, "prio": 3, "licencja": 'MIT', "status": 'referencja projektowa'},]

# Narzedzia platne/wysylkowe wymagaja zgody czlowieka przed wywolaniem
# (fail-closed, jak agent przegladarki i confirmOverUsd).
PAID_KEYWORDS = ("pay", "payment", "purchase", "buy", "platn", "kup",
                 "invoice", "checkout", "billing")
SEND_KEYWORDS = ("send", "submit", "sms", "email", "mail", "message",
                 "wyslij", "wiadomosc", "post", "publish")


def classify_tool(tool):
    """Ryzyko narzedzia: 'platne' | 'wysylka' | 'lokalne'.

    Adnotacje MCP maja pierwszenstwo: readOnlyHint=True to lokalne,
    destructiveHint/openWorldHint podnosza do wysylki. Bez adnotacji
    decyduja slowa kluczowe nazwy i opisu; narzedzie bez slow
    platnych/wysylkowych i bez adnotacji ryzyka jest lokalne.
    """
    ann = tool.get("annotations") or {}
    if ann.get("readOnlyHint") is True:
        return "lokalne"
    text = (tool.get("name", "") + " " + tool.get("description", "")).lower()
    if any(k in text for k in PAID_KEYWORDS):
        return "platne"
    if any(k in text for k in SEND_KEYWORDS):
        return "wysylka"
    if ann.get("destructiveHint") or ann.get("openWorldHint"):
        return "wysylka"
    return "lokalne"


def requires_consent(tool):
    return classify_tool(tool) in ("platne", "wysylka")


def servers_by_wave(wave=None):
    return [s for s in SERVER_REGISTRY if wave is None or s["fala"] == wave]


def registry_summary():
    waves = {}
    for s in SERVER_REGISTRY:
        waves[s["fala"]] = waves.get(s["fala"], 0) + 1
    return {"razem": len(SERVER_REGISTRY), "fale": waves}


def mock_chatplus_server():
    """Mock z narzedziami kazdej klasy ryzyka (offline, 0 zl)."""
    server = MockMcpServer(name="chatplus-mock", version="0.1")

    @server.tool("echo", "Zwraca tekst (lokalne, read-only)",
                 annotations={"readOnlyHint": True})
    def echo(text=""):
        return text

    @server.tool("send_message", "Wysyla wiadomosc (wymaga zgody)",
                 annotations={"openWorldHint": True})
    def send_message(text=""):
        return f"wyslano (mock): {text}"

    @server.tool("pay_invoice", "Placi fakture (wymaga zgody)",
                 annotations={"destructiveHint": True})
    def pay_invoice(amount="0"):
        return f"oplacono (mock): {amount}"

    return server
