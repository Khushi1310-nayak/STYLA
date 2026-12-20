"""Quick health check for every configured LLM provider.

Usage (from the repository root):

    python scripts/check_providers.py

Sends one tiny prompt per provider and reports OK / FAILED.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from styla.config import load_env
from styla.tools.llm import LLMClient


def main() -> None:
    load_env()
    client = LLMClient.from_env()
    if not client:
        print("No provider keys found. Copy .env.example to .env first.")
        return
    for provider in client.providers:
        single = LLMClient([provider])
        try:
            reply = single.complete("Reply with exactly: OK", max_tokens=200, temperature=0)
            print(f"[OK]     {provider.name:10s} ({provider.model}) -> {reply.strip()[:60]!r}")
        except Exception as exc:
            print(f"[FAILED] {provider.name:10s} ({provider.model}) -> {exc}")


if __name__ == "__main__":
    main()
