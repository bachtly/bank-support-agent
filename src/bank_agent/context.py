"""Agent runtime configuration, read from the environment.

The caller supplies the actual bank policy, tools and conversation at run
time (see the benchmark adapter in bench/); this module only holds the
model config for the LangChain agent itself.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentContext:
    """Model configuration for the bank agent."""

    model: str = os.environ.get("BANK_AGENT_MODEL", "anthropic:claude-sonnet-4-5")


def get_context() -> AgentContext:
    """Build the agent context from the current environment."""
    return AgentContext()
