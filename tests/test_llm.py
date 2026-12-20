import pytest

from styla.tools.llm import LLMError, extract_json


def test_extract_json_plain():
    assert extract_json('{"trends": ["pastels"]}') == {"trends": ["pastels"]}


def test_extract_json_with_surrounding_text():
    raw = 'Sure! Here is the result:\n{"winner": "White T-shirt, Blue Jeans"}\nHope it helps.'
    assert extract_json(raw) == {"winner": "White T-shirt, Blue Jeans"}


def test_extract_json_fenced():
    raw = '```json\n{"confidence": 0.9}\n```'
    assert extract_json(raw) == {"confidence": 0.9}


def test_extract_json_invalid_raises():
    with pytest.raises(LLMError):
        extract_json("no json here")


def test_circuit_breaker_skips_failing_provider():
    from styla.tools.llm import LLMClient, ProviderConfig

    class MixedClient(LLMClient):
        def __init__(self):
            super().__init__(
                [ProviderConfig("gemini", "k", "m"), ProviderConfig("groq", "k", "m")]
            )
            self.calls: list[str] = []

        def _call(self, provider, prompt, *, system, temperature, max_tokens):
            self.calls.append(provider.name)
            if provider.name == "gemini":
                raise LLMError("boom")
            return "ok"

    client = MixedClient()
    for _ in range(3):
        assert client.complete("hi") == "ok"
    # two gemini failures open the circuit; the third call skips it entirely
    assert client.calls.count("gemini") == 2
    assert client.calls.count("groq") == 3


def test_from_env_includes_huggingface(monkeypatch):
    from styla.tools.llm import LLMClient

    monkeypatch.setenv("LLM_PROVIDER_ORDER", "huggingface")
    monkeypatch.setenv("HF_TOKEN", "hf_test_token")
    monkeypatch.setenv("HF_MODEL", "Qwen/Qwen-Test")

    client = LLMClient.from_env()

    assert client is not None
    assert client.provider_names == ["huggingface"]
    assert client.providers[0].model == "Qwen/Qwen-Test"
