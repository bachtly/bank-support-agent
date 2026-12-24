from typing import Optional

import litellm
from langchain_core.messages import AIMessage

_TIER_TOKENS = 100_000


def usage_and_cost(
    message: AIMessage, model: str
) -> tuple[Optional[dict], Optional[float]]:
    usage = message.usage_metadata
    if usage is None:
        return None, None
    tau2_usage = {
        "prompt_tokens": usage["input_tokens"],
        "completion_tokens": usage["output_tokens"],
    }
    rates = litellm.model_cost.get(model.split(":", 1)[-1])
    if rates is None:
        return tau2_usage, None

    # Not litellm.cost_per_token: it drops the >100k tier keys (Haiku 5.5).
    tier = ""
    if usage["input_tokens"] > _TIER_TOKENS:
        if "input_cost_per_token_above_100k_tokens" in rates:
            tier = "_above_100k_tokens"

    details = usage.get("input_token_details") or {}
    cache_read = details.get("cache_read") or 0
    cache_write = sum(
        details.get(key) or 0
        for key in (
            "cache_creation",
            "ephemeral_5m_input_tokens",
            "ephemeral_1h_input_tokens",
        )
    )
    uncached = usage["input_tokens"] - cache_read - cache_write
    cost = (
        uncached * rates["input_cost_per_token" + tier]
        + cache_read * rates.get("cache_read_input_token_cost" + tier, 0)
        + cache_write * rates.get("cache_creation_input_token_cost" + tier, 0)
        + usage["output_tokens"] * rates["output_cost_per_token" + tier]
    )
    return tau2_usage, cost
