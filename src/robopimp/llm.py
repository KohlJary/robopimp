"""LLM backends for the harness. Opt-in; nothing here runs unless you ask.

complete(system, messages) -> str. Backends: anthropic (ANTHROPIC_API_KEY),
ollama (local), and Scripted (deterministic, for tests).
"""
from __future__ import annotations
import json, os, re, urllib.error, urllib.request


class Scripted:
    def __init__(self, replies):
        self.replies, self.i = list(replies), 0

    def complete(self, system: str, messages: list) -> str:
        r = self.replies[min(self.i, len(self.replies) - 1)]
        self.i += 1
        return r(system, messages) if callable(r) else r


class Anthropic:
    def __init__(self, model: str = "claude-haiku-5-5", max_tokens: int = 2000):
        self.model, self.max_tokens = model, max_tokens
        self.key = os.environ["ANTHROPIC_API_KEY"]

    def complete(self, system: str, messages: list) -> str:
        messages = [{**m, "content": m["content"] or "(silence)"} for m in messages]
        body = json.dumps({"model": self.model, "max_tokens": self.max_tokens, "system": system,
                           "messages": messages}).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"anthropic {e.code}: {e.read()[:300]!r}") from None
        return "".join(b.get("text", "") for b in d["content"] if b["type"] == "text")


class Ollama:
    def __init__(self, model: str = "qwen3:8b", host: str = "http://localhost:11434"):
        self.model, self.host = model, host

    def complete(self, system: str, messages: list) -> str:
        messages = [{**m, "content": m["content"] or "(silence)"} for m in messages]
        body = json.dumps({"model": self.model, "stream": False, "think": False, "keep_alive": "5m",
                           "messages": [{"role": "system", "content": system}] + messages,
                           "options": {"num_predict": 400}}).encode()
        req = urllib.request.Request(f"{self.host}/api/chat", body, {"Content-Type": "application/json"})
        t = json.load(urllib.request.urlopen(req, timeout=300))["message"]["content"]
        return re.sub(r"<think>.*?</think>", "", t, flags=re.S).strip()


def backend(name: str, model: str | None = None):
    if name == "anthropic":
        return Anthropic(model or "claude-haiku-5-5")
    if name == "ollama":
        return Ollama(model or "qwen3:8b")
    raise ValueError(name)


def first_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}
