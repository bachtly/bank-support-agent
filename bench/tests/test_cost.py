import litellm
import pytest
from langchain_core.messages import AIMessage

from tau2_adapter.cost import usage_and_cost

RATES = {
    "input_cost_per_token": 1.0,
    "output_cost_per_token": 10.0,
    "cache_read_input_token_cost": 0.5,
    "input_cost_per_token_above_100k_tokens": 5.0,
    "output_cost_per_token_above_100k_tokens": 50.0,
}


@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    monkeypatch.setitem(litellm.model_cost, "fake-model", RATES)


def _message(input_tokens, output_tokens, cache_read=0):
    return AIMessage(
        content="hi",
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "input_token_details": {"cache_read": cache_read},
        },
    )


def test_usage_and_cost_from_usage_metadata():
    usage, cost = usage_and_cost(_message(100, 2, cache_read=40), "anthropic:fake-model")
    assert usage == {"prompt_tokens": 100, "completion_tokens": 2}
    assert cost == 60 * 1.0 + 40 * 0.5 + 2 * 10.0


def test_long_prompt_uses_higher_tier():
    _, cost = usage_and_cost(_message(100_001, 2), "anthropic:fake-model")
    assert cost == 100_001 * 5.0 + 2 * 50.0


def test_unknown_model_has_usage_but_no_cost():
    usage, cost = usage_and_cost(_message(1, 1), "anthropic:no-such-model")
    assert usage is not None
    assert cost is None


def test_missing_usage_metadata():
    assert usage_and_cost(AIMessage(content="hi"), "anthropic:fake-model") == (None, None)
