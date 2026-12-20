"""Seed data used by the demo script and tests (mirrors the notebook)."""

from styla.models import UserProfile, WardrobeItem


def demo_profile() -> UserProfile:
    wardrobe = [
        WardrobeItem("i1", "White T-shirt", "top", "white", ["summer"], 1),
        WardrobeItem("i2", "Blue Jeans", "bottom", "blue", ["all"], 1),
        WardrobeItem("i3", "Black Blazer", "outer", "black", ["winter", "fall"], 4),
        WardrobeItem("i4", "Red Dress", "onepiece", "red", ["spring", "summer"], 5),
        WardrobeItem("i5", "Sneakers", "shoes", "white", ["all"], 1),
        WardrobeItem("i6", "Ankle Boots", "shoes", "black", ["fall", "winter"], 3),
        WardrobeItem("i7", "Neutral Scarf", "accessory", "beige", ["winter", "fall"], 1),
    ]
    return UserProfile(
        user_id="user_001",
        preferred_colors=["blue", "white"],
        body_shape="apple",
        wardrobe=wardrobe,
    )
