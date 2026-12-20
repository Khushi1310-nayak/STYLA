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
