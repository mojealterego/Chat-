#!/usr/bin/env python3
"""Kontrakty interfejsów modułów fali 1 integracji (kod własny).

Każda pozycja fali 1 wpina się w jeden z tych kontraktów — jako
włączenie z atrybucją (MIT/Apache), własny zamiennik albo narzędzie
za zaporą IPC/MCP. Kontrakt jest nasz; implementacja cudza wchodzi
tylko po intake licencji (docs/FALA-1-INTEGRACJA.md).
"""
from typing import Protocol


class ModelEngine(Protocol):
    """llama.cpp / Llamatik / llmedge / local-llms-on-android."""
    def generate(self, prompt: str, max_tokens: int = 512) -> str: ...
    def model_status(self) -> dict: ...


class ChatGateway(Protocol):
    """paulaai2 (własny adapter), Omega-Chat, maskan (zamiennik)."""
    def send(self, session_id: str, text: str) -> str: ...
    def route(self, task: str) -> str: ...  # id modelu z katalogu


class McpClient(Protocol):
    """OMEGA-MCP-Server, localmind, agent, mcp-context-forge, engram."""
    def list_tools(self) -> list: ...
    def call_tool(self, name: str, arguments: dict) -> dict: ...


class MemoryStore(Protocol):
    """graphiti, engram, llama_index (referencja/własny zamiennik)."""
    def remember(self, text: str, meta: dict) -> str: ...
    def recall(self, query: str, limit: int = 5) -> list: ...


class RagIndex(Protocol):
    """anything-llm, llama_index — własny lekki indeks wektorowy."""
    def add_document(self, doc_id: str, text: str) -> None: ...
    def search(self, query: str, limit: int = 5) -> list: ...


class VoiceEngine(Protocol):
    """llmedge, Llamatik, OGAM — STT/TTS on-device po intake."""
    def transcribe(self, wav_path: str) -> str: ...
    def synthesize(self, text: str, wav_path: str) -> None: ...


class AgentRuntime(Protocol):
    """hermes-mobile, Kai, PhoneClaw, Rivo-Agent-Application."""
    def run_task(self, brief: str) -> dict: ...
    def cancel(self, task_id: str) -> None: ...


CONTRACTS = {
    "ModelEngine": "rdzeń czatu/LLM, modele/RAG",
    "ChatGateway": "rdzeń czatu/LLM",
    "McpClient": "MCP",
    "MemoryStore": "agenci/pamięć",
    "RagIndex": "modele/RAG",
    "VoiceEngine": "głos",
    "AgentRuntime": "agenci/pamięć",
}
