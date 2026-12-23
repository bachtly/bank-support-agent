"""No module-level `graph` here on purpose: `create_agent` needs the bank's
tools and policy text, known only once a caller (see bench/) supplies them
at run time. `langgraph.json` should point at a thin wrapper once an adapter
can supply them, not at this module directly in its current form.
"""

from typing import Any, Sequence

from langchain.agents import create_agent

from bank_agent.context import get_context
from bank_agent.prompts import SYSTEM_PROMPT


def build_agent(tools: Sequence[Any], policy: str, model: str | None = None):
    ctx = get_context()
    system_prompt = f"{SYSTEM_PROMPT}\n\n<policy>\n{policy}\n</policy>"
    return create_agent(
        model=model or ctx.model,
        tools=list(tools),
        system_prompt=system_prompt,
    )
