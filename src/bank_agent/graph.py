"""Builds the LangChain v1 agent graph used for the bank-support task.

There is no module-level `graph` here on purpose: `create_agent` needs the
bank's tools and policy text, and those are only known once the caller
supplies them at run time (see the benchmark adapter in bench/). A graph
built before that would have no tools and no policy, so `langgraph dev` /
`langgraph.json` should point at a thin wrapper once an adapter can supply
them, not at this module directly in its current form.
"""

from typing import Any, Sequence

from langchain.agents import create_agent

from bank_agent.context import get_context
from bank_agent.prompts import SYSTEM_PROMPT


def build_agent(tools: Sequence[Any], policy: str, model: str | None = None):
    """Build a LangChain v1 agent for one bank-support conversation.

    Args:
        tools: Bank tools for this task (supplied by the caller at run time).
        policy: The bank's customer-service policy text for this task
            (supplied by the caller at run time).
        model: Optional model override; defaults to the configured model.
    """
    ctx = get_context()
    system_prompt = f"{SYSTEM_PROMPT}\n\n<policy>\n{policy}\n</policy>"
    return create_agent(
        model=model or ctx.model,
        tools=list(tools),
        system_prompt=system_prompt,
    )
