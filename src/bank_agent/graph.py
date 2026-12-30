"""No module-level `graph` here on purpose: `create_agent` needs the bank's
tools and policy text, known only once a caller (see bench/) supplies them
at run time. `langgraph.json` should point at a thin wrapper once an adapter
can supply them, not at this module directly in its current form.
"""

from typing import Any, Sequence

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from bank_agent.context import get_context
from bank_agent.prompts import SYSTEM_PROMPT

# The SDK waits for `retry-after`, or backs off exponentially with jitter, so this
# only sets how long we stay patient. Don't add `.with_retry()`: the layers multiply.
MAX_RETRIES = 6


def render_system_prompt(policy: str) -> str:
    return f"{SYSTEM_PROMPT}\n\n<policy>\n{policy}\n</policy>"


def _init_model(model: str | None):
    return init_chat_model(model or get_context().model, max_retries=MAX_RETRIES)


def build_agent(tools: Sequence[Any], policy: str, model: str | None = None):
    return create_agent(
        model=_init_model(model),
        tools=list(tools),
        system_prompt=render_system_prompt(policy),
    )


def build_chat_model(tools: Sequence[Any], model: str | None = None):
    """A single bound chat model call, for callers that execute tools themselves
    (e.g. tau2, which runs tool calls and replies with its own ToolMessage) and so
    must not use `create_agent`'s own tool-execution loop."""
    chat = _init_model(model)
    return chat.bind_tools(list(tools)) if tools else chat
