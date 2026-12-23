from styla.eval_harness import EvalCase, golden_cases, run_suite, score_result
from styla.models import UserProfile, WardrobeItem
from styla.preferences import build_preference_context


def _case() -> EvalCase:
    profile = UserProfile(
        user_id="u1",
        preferred_colors=["white"],
        wardrobe=[
            WardrobeItem("t1", "Shirt", "top", "white", ["all"], 3),
            WardrobeItem("b1", "Trousers", "bottom", "black", ["all"], 3),
            WardrobeItem("s1", "Loafers", "shoes", "black", ["all"], 3),
            WardrobeItem("a1", "Watch", "accessory", "black", ["all"], 2),
        ],
    )
    return EvalCase("office", profile, "business", 18)


def test_score_result_metrics():
    result = {
        "final_recommendations": [
            {
                "desc": "Shirt, Trousers, Loafers, Watch",
                "items": ["t1", "b1", "s1", "a1"],
                "accessory_suggestion": "A watch",
                "score": 1.0,
            }
        ],
        "evaluation": {"confidence": 0.8},
    }
    metrics = score_result(_case(), result)
    assert metrics["complete"] == 1.0
    assert metrics["accessorized"] == 1.0
    assert metrics["formality_gap"] == 0.25  # |3 - mean(3, 3, 3, 2)|
    assert metrics["pass"] == 1.0
    assert metrics["confidence"] == 0.8


def test_score_result_empty():
    metrics = score_result(_case(), {"final_recommendations": []})
    assert metrics["pass"] == 0.0
    assert metrics["complete"] == 0.0


def test_run_suite_offline():
    suite = run_suite(golden_cases(), seed=3)
    assert len(suite["results"]) == 3
    assert 0.0 <= suite["summary"]["pass"] <= 1.0
    assert 0.0 <= suite["summary"]["formality_gap"] <= 5.0


def test_build_preference_context():
    feedback = [
        {"rating": 1, "looks": ["Red dress, Heels"], "comment": "loved it"},
        {"rating": -1, "looks": ["Neon tee, Shorts"], "comment": ""},
    ]
    history = [{"candidates": [{"desc": "Old look"}]}]
    context = build_preference_context(feedback, history)
    assert "Liked looks: Red dress, Heels" in context
    assert "Disliked looks: Neon tee, Shorts" in context
    assert "Feedback notes: loved it" in context
    assert "Recently shown (prefer alternatives): Old look" in context


def test_build_preference_context_empty():
    assert build_preference_context([], []) == ""
