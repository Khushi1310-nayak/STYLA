"""Drive the STYLA MCP server like an MCP host would.

Connects over stdio, adds wardrobe items, styles a date-night outfit, reads
history and rates it - all through MCP tool calls. Uses a throwaway SQLite
database so real data is untouched.

Usage (from the repository root):

    python scripts/demo_mcp_client.py
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

USER = "mcp_demo"

WARDROBE = [
    {"user_id": USER, "label": "White T-shirt", "category": "top", "color": "white", "season_tags": ["summer"], "formality": 1},
    {"user_id": USER, "label": "Blue Jeans", "category": "bottom", "color": "blue", "season_tags": ["all"], "formality": 1},
    {"user_id": USER, "label": "Black Blazer", "category": "outer", "color": "black", "season_tags": ["fall", "winter"], "formality": 4},
    {"user_id": USER, "label": "White Sneakers", "category": "shoes", "color": "white", "season_tags": ["all"], "formality": 1},
    {"user_id": USER, "label": "Black Watch", "category": "accessory", "color": "black", "season_tags": ["all"], "formality": 2},
]


def _payload(result) -> object:
    """First content block as JSON (for tools returning a single object)."""
    return json.loads(result.content[0].text)


def _payloads(result) -> list:
    """All content blocks as JSON (FastMCP emits one block per list element)."""
    return [json.loads(block.text) for block in result.content]


async def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    db_path = Path(tempfile.gettempdir()) / "styla_mcp_demo.db"
    if db_path.exists():
        db_path.unlink()
    env = {
        **os.environ,
        "STYLA_DB_PATH": str(db_path),
        "SUPABASE_URL": "",
        "SUPABASE_KEY": "",
    }
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "styla.mcp_server"], env=env
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print(f"tools: {[tool.name for tool in tools.tools]}")

            for item in WARDROBE:
                saved = _payload(await session.call_tool("add_wardrobe_item", item))
                print(f"added: {saved['label']} ({saved['category']}) id={saved['id']}")

            wardrobe = _payloads(await session.call_tool("list_wardrobe", {"user_id": USER}))
            print(f"wardrobe: {len(wardrobe)} items")

            result = await session.call_tool(
                "style_outfit", {"user_id": USER, "event_type": "date", "temp_c": 18}
            )
            if result.isError:
                print(f"stylize failed: {result.content[0].text[:300]}")
                return
            styled = _payload(result)
            print(f"stylize: outfit #{styled['outfit_id']}")
            for i, outfit in enumerate(styled["final_recommendations"], 1):
                print(f"  #{i} {outfit['desc']} (score {outfit['score']})")
            evaluation = styled["evaluation"]
            print(f"  winner: {evaluation.get('winner')}")
            print(f"  confidence: {evaluation.get('confidence')} [{evaluation.get('source')}]")

            history = _payloads(await session.call_tool("outfit_history", {"user_id": USER, "limit": 5}))
            print(f"history: {len(history)} saved outfit(s)")

            rated = _payload(
                await session.call_tool(
                    "rate_outfit",
                    {"user_id": USER, "outfit_id": styled["outfit_id"], "rating": 1, "comment": "demo"},
                )
            )
            print(f"rated: {rated}")


if __name__ == "__main__":
    asyncio.run(main())
