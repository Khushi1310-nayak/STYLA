from styla.demo_data import demo_profile
from styla.orchestrator import StylaOrchestrator


class FakeLLM:
    """Minimal LLMClient stand-in - lets tests exercise the LLM code paths
    without any network calls."""

    def __init__(self, payload: dict):
        self.payload = payload
        self.providers = ["fake"]

    def complete_json(self, prompt: str, *, system: str | None = None, **kwargs) -> dict:
        return dict(self.payload)

    def complete(self, prompt: str, *, system: str | None = None, **kwargs) -> str:
        return "{}"


def _run(event_type: str, temp_c: float, seed: int = 7) -> dict:
    orch = StylaOrchestrator(seed=seed)
    orch.memory.register_profile(demo_profile())
    return orch.generate_outfits("user_001", event_type=event_type, temp_c=temp_c)


def test_orchestrator_returns_recommendations():
    result = _run("casual", 28)
    recommendations = result["final_recommendations"]
    assert recommendations, "expected at least one recommendation"
    assert all("accessory_suggestion" in rec for rec in recommendations)
    assert result["weather"]["temp_c"] == 28


def test_offline_mode_uses_fallbacks():
    result = _run("casual", 28)
    assert result["trends"]["source"] == "mock"
    assert result["evaluation"]["source"] == "heuristic"


def test_same_seed_same_output():
    first = _run("date", 12, seed=123)["final_recommendations"]
    second = _run("date", 12, seed=123)["final_recommendations"]
    assert first == second


def test_history_is_recorded():
    orch = StylaOrchestrator(seed=1)
    profile = demo_profile()
    orch.memory.register_profile(profile)
    orch.generate_outfits("user_001", event_type="party", temp_c=20)
    assert len(profile.past_outfits) == 1
    assert len(orch.memory.logs) == 1


def test_llm_backed_trend_agent():
    from styla.agents.trend import TrendAgent
    from styla.memory import SessionMemory

    memory = SessionMemory()
    agent = TrendAgent(
        "TrendAgent", memory, llm=FakeLLM({"trends": ["quiet luxury"], "notes": "test"})
    )
    result = agent.run()
    assert result["source"] == "llm"
    assert result["trends"] == ["quiet luxury"]
    assert memory.trends == ["quiet luxury"]


def test_evaluate_recommendations_marks_best_half():
    from styla.evaluation import evaluate_recommendations

    recs = [
        {"desc": "low", "score": -3.0, "accessory_suggestion": "watch"},
        {"desc": "high", "score": 8.0, "accessory_suggestion": "necklace"},
    ]
    results = evaluate_recommendations(recs)
    assert [r["pass"] for r in results] == [False, True]
