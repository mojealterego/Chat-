#!/usr/bin/env python3
"""Czat lokalny Chat+ (fala 1) — kod własny.

Sesja czatu rozmawia tylko z interfejsem ChatEngine: mock
deterministyczny (testy, 0 zł, bez wag) albo adapter llama.cpp
z punktu 3 Game Buildera (gamebuilder/agents/engine.py —
kontraktowy, zewnętrzna binarka llama-cli, model GGUF po
weryfikacji SHA-256 przez manager.py). Żaden kod cudzych
repozytoriów fali 1 nie jest tu kopiowany; wzorce UX/API
(pocketpal-ai, ollama, oxproxion, localmind) są referencją.
"""
import subprocess


class ChatEngine:
    name = "abstract"

    def reply(self, history, user_text):
        raise NotImplementedError


class MockChatEngine(ChatEngine):
    """Deterministyczny mock: echo z kontekstem, streaming po słowach."""
    name = "mock"

    def reply(self, history, user_text):
        turns = len([m for m in history if m["role"] == "user"])
        return (f"[mock, tura {turns + 1}] Rozumiem: "
                f"„{user_text.strip()}”. Prawdziwa odpowiedź pojawi "
                "się po podłączeniu modelu GGUF z katalogu.")

    def stream(self, history, user_text):
        for word in self.reply(history, user_text).split(" "):
            yield word + " "


class LlamaCppChatAdapter(ChatEngine):
    """Adapter kontraktowy llama.cpp (MIT, osobny intake binarki).

    Wymaga: ścieżki do llama-cli i modelu .gguf w stanie ready
    (manager.ModelManager). Bez nich odmawia — nie pobiera nic sam.
    """
    name = "llama.cpp"

    def __init__(self, binary=None, model_path=None):
        self.binary = binary
        self.model_path = model_path

    def reply(self, history, user_text):
        if not self.binary or not self.model_path:
            raise RuntimeError(
                "llama.cpp: brak binarki lub modelu GGUF (stan ready) "
                "— czat działa na mocku do czasu intake wag")
        prompt = build_prompt(history, user_text)
        out = subprocess.run(
            [self.binary, "-m", self.model_path, "-p", prompt,
             "--no-display-prompt", "-n", "512"],
            capture_output=True, text=True, timeout=300)
        if out.returncode != 0:
            raise RuntimeError(f"llama-cli błąd: {out.stderr[:200]}")
        return out.stdout.strip()


def build_prompt(history, user_text, system="Jesteś Chat+, lokalnym "
                 "asystentem. Odpowiadaj po polsku, konkretnie."):
    lines = [f"System: {system}"]
    for msg in history:
        who = "Użytkownik" if msg["role"] == "user" else "Asystent"
        lines.append(f"{who}: {msg['text']}")
    lines.append(f"Użytkownik: {user_text}")
    lines.append("Asystent:")
    return "\n".join(lines)


class ChatSession:
    def __init__(self, engine=None, system=None):
        self.engine = engine or MockChatEngine()
        self.system = system
        self.history = []

    def send(self, user_text):
        if not user_text.strip():
            raise ValueError("pusta wiadomość")
        answer = self.engine.reply(self.history, user_text)
        self.history.append({"role": "user", "text": user_text})
        self.history.append({"role": "assistant", "text": answer})
        return answer
