"""Turn stored feedback and history into guidance for the styling agents."""

from __future__ import annotations

from typing import Any


def _unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def build_preference_context(
    feedback: list[dict[str, Any]],
    history: list[dict[str, Any]] | None = None,
) -> str:
    """Summarize likes/dislikes and recent looks as a short prompt context.

    Returns an empty string when there is nothing to learn from, so callers
    can pass it to agents unconditionally.
    """
    liked = _unique([look for entry in feedback if entry.get("rating", 0) > 0 for look in entry.get("looks", [])])
    disliked = _unique([look for entry in feedback if entry.get("rating", 0) < 0 for look in entry.get("looks", [])])
    comments = _unique([str(entry.get("comment", "")).strip() for entry in feedback])

    lines: list[str] = []
    if liked:
        lines.append("Liked looks: " + "; ".join(liked))
    if disliked:
        lines.append("Disliked looks: " + "; ".join(disliked))
    if comments:
        lines.append("Feedback notes: " + "; ".join(comments))

    if history:
        recent = _unique(
            [
                candidate.get("desc", "")
                for entry in history[:5]
                for candidate in (entry.get("candidates") or [])[:1]
            ]
        )
        if recent:
            lines.append("Recently shown (prefer alternatives): " + "; ".join(recent))

    return "\n".join(lines)
