import pytest
from langchain_core.messages import AIMessage

from tau2_adapter.cost import usage_and_cost

HAIKU = "anthropic:claude-haiku-5-5"


def _message(input_tokens, output_tokens, **details):
    return AIMessage(
        content="hi",
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "input_token_details": details,
        },
    )


def test_usage_and_cost_from_usage_metadata():
    usage, cost = usage_and_cost(_message(10_000, 1000), HAIKU)
    assert usage == {"prompt_tokens": 10_000, "completion_tokens": 1000}
    assert cost == pytest.approx(0.0015)


def test_long_prompt_uses_higher_tier():
    _, cost = usage_and_cost(_message(150_000, 1000), HAIKU)
    assert cost == pytest.approx(0.0775)


def test_cache_reads_and_writes_are_part_of_input_tokens():
    message = _message(
        10_000,
        0,
        cache_read=4000,
        cache_creation=0,
        ephemeral_5m_input_tokens=2000,
        ephemeral_1h_input_tokens=1000,
    )
    _, cost = usage_and_cost(message, HAIKU)
    assert cost == pytest.approx((3000 * 0.1 + 4000 * 0.01 + 2000 * 0.125 + 1000 * 0.2) / 1e6)


@pytest.mark.parametrize("model", ["anthropic:no-such-model", "no-such-provider:x"])
def test_unknown_model_has_usage_but_no_cost(model):
    usage, cost = usage_and_cost(_message(1, 1), model)
    assert usage is not None
    assert cost is None


def test_missing_usage_metadata():
    assert usage_and_cost(AIMessage(content="hi"), HAIKU) == (None, None)
