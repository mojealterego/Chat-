#!/usr/bin/env python3
"""MCP w Androidzie: logika chatcore/mcp.py + audyt statyczny Kotlin."""
import json
import pathlib
import unittest

from chatcore.mcp import (McpClient, McpError, SERVER_REGISTRY,
                          classify_tool, mock_chatplus_server,
                          registry_summary, requires_consent,
                          servers_by_wave)

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego" \
            "/chatplus/gamebuilder"


class TestMcpLogika(unittest.TestCase):
    def test_rejestr_31_z_integracji(self):
        self.assertEqual(len(SERVER_REGISTRY), 31)
        self.assertEqual(registry_summary()["razem"], 31)
        self.assertEqual(sum(registry_summary()["fale"].values()), 31)
        repos = [s["repo"] for s in SERVER_REGISTRY]
        self.assertEqual(len(set(repos)), 31)
        for s in SERVER_REGISTRY:
            self.assertIn(s["fala"], (1, 2, 3, 4))
            self.assertTrue(s["licencja"])

    def test_fale(self):
        self.assertTrue(servers_by_wave(1))
        self.assertEqual(len(servers_by_wave()),
                         sum(len(servers_by_wave(f)) for f in (1, 2, 3, 4)))

    def test_klasyfikacja(self):
        self.assertEqual(classify_tool(
            {"name": "echo", "annotations": {"readOnlyHint": True}}),
            "lokalne")
        self.assertEqual(classify_tool({"name": "pay_invoice"}), "platne")
        self.assertEqual(classify_tool({"name": "send_sms"}), "wysylka")
        self.assertEqual(classify_tool(
            {"name": "run", "annotations": {"destructiveHint": True}}),
            "wysylka")
        self.assertFalse(requires_consent({"name": "echo"}))

    def test_mock_i_zgoda_fail_closed(self):
        client = McpClient(mock_chatplus_server().transport())
        tools = {t["name"]: t for t in client.list_tools()}
        self.assertEqual(set(tools), {"echo", "send_message", "pay_invoice"})
        self.assertIn("Chat+", str(client.call_tool(
            "echo", {"text": "Chat+"})))
        for name in ("send_message", "pay_invoice"):
            with self.assertRaises(McpError) as ctx:
                client.call_tool(name, {"text": "x", "amount": "1"})
            self.assertEqual(ctx.exception.code, -32001)

    def test_zgoda_czlowieka_przepuszcza(self):
        seen = []
        client = McpClient(mock_chatplus_server().transport(),
                           confirm=lambda t: seen.append(t["name"]) or True)
        self.assertIn("wyslano", str(client.call_tool(
            "send_message", {"text": "hej"})))
        self.assertIn("oplacono", str(client.call_tool(
            "pay_invoice", {"amount": "10"})))
        self.assertEqual(seen, ["send_message", "pay_invoice"])

    def test_odmowa_zgody_blokuje(self):
        client = McpClient(mock_chatplus_server().transport(),
                           confirm=lambda t: False)
        with self.assertRaises(McpError):
            client.call_tool("pay_invoice", {"amount": "1"})


class TestMcpAndroidStatyczny(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_kt = (KT / "McpClient.kt").read_text(encoding="utf-8")
        cls.card_kt = (KT / "McpCard.kt").read_text(encoding="utf-8")
        cls.main_kt = (KT / "MainActivity.kt").read_text(encoding="utf-8")
        cls.strings_kt = (KT / "Strings.kt").read_text(encoding="utf-8")

    def test_klient_jsonrpc_i_zgoda(self):
        for needle in ("initialize", "tools/list", "tools/call",
                       "requiresConsent", "-32001", "MockMcpTransport",
                       "McpToolRisk"):
            self.assertIn(needle, self.client_kt)

    def test_rejestr_kotlin_31(self):
        self.assertEqual(self.client_kt.count("McpServerEntry("), 32)
        for s in SERVER_REGISTRY:
            self.assertIn(f'"{s["repo"]}"', self.client_kt)

    def test_karta_i_nawigacja(self):
        self.assertIn("McpCard", self.card_kt)
        self.assertIn("MCP_SERVER_REGISTRY", self.card_kt)
        self.assertIn('MCP("modul.mcp")', self.main_kt)
        self.assertIn("McpCard(language)", self.main_kt)
        # surowe Button tylko w wrapperach UiCommon
        self.assertNotIn(" Button(", self.card_kt)

    def test_teksty_pl_en(self):
        for key in ("modul.mcp", "karta.mcp.tytul", "karta.mcp.zgoda_nie",
                    "karta.mcp.ryzyko.platne"):
            self.assertEqual(self.strings_kt.count(f'"{key}"'), 2, key)


if __name__ == "__main__":
    unittest.main()
