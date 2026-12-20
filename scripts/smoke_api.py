"""Smoke-test a running STYLA API.

Usage:
    python run_api.py          # in one terminal
    python scripts/smoke_api.py  # in another
"""

from __future__ import annotations

import sys
import time

import requests

BASE = "http://127.0.0.1:8000"
USER = "smoke_user"

WARDROBE = [
    {"label": "White T-shirt", "category": "top", "color": "white", "season_tags": ["summer"], "formality": 1},
    {"label": "Blue Jeans", "category": "bottom", "color": "blue", "season_tags": ["all"], "formality": 1},
    {"label": "Black Blazer", "category": "outer", "color": "black", "season_tags": ["fall", "winter"], "formality": 4},
    {"label": "White Sneakers", "category": "shoes", "color": "white", "season_tags": ["all"], "formality": 1},
    {"label": "Black Watch", "category": "accessory", "color": "black", "season_tags": ["all"], "formality": 2},
]


def wait_until_up(timeout: int = 30) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if requests.get(f"{BASE}/health", timeout=2).ok:
                return
        except requests.RequestException:
            pass
        time.sleep(1)
    raise SystemExit("API did not start within the timeout")


def main() -> None:
    # LLM output can contain characters the legacy Windows console cannot print.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    wait_until_up()

    health = requests.get(f"{BASE}/health", timeout=5).json()
    print("health:", health)

    for item in WARDROBE:
        created = requests.post(f"{BASE}/users/{USER}/wardrobe", json=item, timeout=10)
        created.raise_for_status()
    wardrobe = requests.get(f"{BASE}/users/{USER}/wardrobe", timeout=10).json()
    print(f"wardrobe: {len(wardrobe)} items")

    styled = requests.post(
        f"{BASE}/stylize",
        json={"user_id": USER, "event_type": "date", "temp_c": 18},
        timeout=300,
    )
    styled.raise_for_status()
    result = styled.json()
    print(f"stylize: outfit #{result['outfit_id']}, winner -> {result['evaluation'].get('winner')}")
    print(f"         evaluation source: {result['evaluation'].get('source')}")

    history = requests.get(f"{BASE}/users/{USER}/history", timeout=10).json()
    print(f"history: {len(history)} saved outfit(s)")

    feedback = requests.post(
        f"{BASE}/feedback",
        json={"user_id": USER, "outfit_id": result["outfit_id"], "rating": 1, "comment": "smoke test"},
        timeout=10,
    )
    feedback.raise_for_status()
    print(f"feedback: saved as #{feedback.json()['feedback_id']}")


if __name__ == "__main__":
    main()
