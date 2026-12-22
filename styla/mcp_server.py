"""STYLA MCP server.

Exposes the full stylist as MCP tools over stdio, so any MCP host (Hermes
Agent, Claude Desktop, ...) can style outfits, manage wardrobes, scan
clothing photos and leave feedback.

Run from the repository root:

    python -m styla.mcp_server

Register it in the host as a stdio server with command ``python`` and args
``["-m", "styla.mcp_server"]``, using the repository root as the working
directory.
"""

from __future__ import annotations

from functools import lru_cache

from mcp.server.fastmcp import FastMCP

from styla.config import load_env
from styla.mcp_tools import StylaTools
from styla.storage import build_storage
from styla.tools.llm import LLMClient

mcp = FastMCP("styla")


@lru_cache(maxsize=1)
def tools() -> StylaTools:
    load_env()
    return StylaTools(build_storage(), LLMClient.from_env())


@mcp.tool()
def style_outfit(
    user_id: str,
    event_type: str = "casual",
    temp_c: float = 22,
    location: str | None = None,
) -> dict:
    """Generate ranked outfit recommendations and save them to history.

    event_type: casual, smart-casual, business, date, party, formal.
    Pass location (e.g. "Mumbai") to use live weather instead of temp_c.
    """
    return tools().style_outfit(
        user_id, event_type=event_type, temp_c=temp_c, location=location
    )


@mcp.tool()
def add_wardrobe_item(
    user_id: str,
    label: str,
    category: str,
    color: str,
    season_tags: list[str] | None = None,
    formality: int = 1,
    image_path: str | None = None,
) -> dict:
    """Add a clothing item (category: top/bottom/outer/onepiece/shoes/accessory).

    formality is 1 (casual) to 5 (formal); season_tags like ["summer", "all"].
    """
    return tools().add_wardrobe_item(
        user_id, label, category, color, season_tags, formality, image_path
    )


@mcp.tool()
def list_wardrobe(user_id: str) -> list[dict]:
    """List a user's wardrobe items."""
    return tools().list_wardrobe(user_id)


@mcp.tool()
def remove_wardrobe_item(user_id: str, item_id: str) -> dict:
    """Remove one item from a user's wardrobe by its id."""
    return tools().remove_wardrobe_item(user_id, item_id)


@mcp.tool()
def scan_wardrobe_photo(user_id: str, image_path: str) -> dict:
    """Tag a clothing photo with the vision model and store it.

    Returns a draft (label, category, color, season_tags, formality,
    confidence, image_path). Confirm it with add_wardrobe_item.
    """
    return tools().scan_wardrobe_photo(user_id, image_path)


@mcp.tool()
def update_profile(
    user_id: str,
    preferred_colors: list[str] | None = None,
    disliked_items: list[str] | None = None,
    body_shape: str | None = None,
) -> dict:
    """Update a user's style profile (colors they love/avoid, body shape)."""
    return tools().update_profile(
        user_id,
        preferred_colors=preferred_colors,
        disliked_items=disliked_items,
        body_shape=body_shape,
    )


@mcp.tool()
def outfit_history(user_id: str, limit: int = 10) -> list[dict]:
    """Show a user's saved outfit history, newest first."""
    return tools().outfit_history(user_id, limit)


@mcp.tool()
def rate_outfit(user_id: str, outfit_id: int, rating: int, comment: str = "") -> dict:
    """Rate a saved outfit: 1 = like, -1 = dislike."""
    return tools().rate_outfit(user_id, outfit_id, rating, comment)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
