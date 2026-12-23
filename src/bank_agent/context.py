import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentContext:
    model: str = os.environ.get("BANK_AGENT_MODEL", "anthropic:claude-sonnet-4-5")


def get_context() -> AgentContext:
    return AgentContext()
