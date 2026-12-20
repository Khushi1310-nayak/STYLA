"""Tag a clothing photo from the command line.

Usage:
    python scripts/check_vision.py path/to/photo.jpg
    python scripts/check_vision.py photo.jpg --provider gemini
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from styla.agents.wardrobe_vision import WardrobeVisionAgent
from styla.config import load_env
from styla.memory import SessionMemory
from styla.tools.llm import LLMClient

MIME_BY_SUFFIX = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Tag a wardrobe photo with the vision model.")
    parser.add_argument("image", type=Path)
    parser.add_argument("--provider", help="restrict to one provider, e.g. gemini")
    args = parser.parse_args()

    load_env()
    llm = LLMClient.from_env()
    if llm and args.provider:
        llm.providers = [p for p in llm.providers if p.name == args.provider]
    if not llm or not llm.providers:
        raise SystemExit("No LLM providers configured (check .env)")

    mime = MIME_BY_SUFFIX.get(args.image.suffix.lower())
    if not mime:
        raise SystemExit(f"Unsupported image type: {args.image.suffix}")

    agent = WardrobeVisionAgent("WardrobeVisionAgent", SessionMemory(), llm=llm)
    draft = agent.run(args.image.read_bytes(), mime_type=mime)
    print(json.dumps(draft, indent=2))


if __name__ == "__main__":
    main()
