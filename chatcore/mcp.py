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

    def __init__(self, transport, client_name="Chat+", client_version="0.1"):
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

    def tool(self, name, description=""):
        def deco(fn):
            self._tools[name] = (description, fn)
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
                     "inputSchema": {"type": "object"}}
                    for n, (d, _) in sorted(self._tools.items())]})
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
