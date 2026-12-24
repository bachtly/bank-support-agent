from typing import Optional

from genai_prices import Usage, calc_price
from langchain_core.messages import AIMessage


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
    details = usage.get("input_token_details") or {}
    cache_write_1h = details.get("ephemeral_1h_input_tokens") or 0
    # langchain-anthropic zeroes cache_creation when it reports the per-TTL keys.
    cache_write = (
        (details.get("cache_creation") or 0)
        + (details.get("ephemeral_5m_input_tokens") or 0)
        + cache_write_1h
    )
    provider_id, _, model_ref = model.rpartition(":")
    try:
        price = calc_price(
            # Like LangChain's, input_tokens here includes the cached tokens.
            Usage(
                input_tokens=usage["input_tokens"],
                output_tokens=usage["output_tokens"],
                cache_read_tokens=details.get("cache_read") or 0,
                cache_write_tokens=cache_write,
                cache_write_1h_tokens=cache_write_1h,
            ),
            model_ref=model_ref,
            provider_id=provider_id or None,
        )
    except LookupError:
        return tau2_usage, None
    return tau2_usage, float(price.total_price)
