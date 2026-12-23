"""Verified against sierra-research/tau2-bench @ v2.0.0 (commit 989d3285): base
class is `tau2.agent.base_agent.HalfDuplexAgent`, requiring `get_init_state`
and `generate_next_message` (see src/tau2/agent/base/participant.py:29-74).

Message/tool conversion isn't implemented yet: doing so without running the
real tau2 message types would mean guessing at their exact fields.
"""

from typing import Optional

from tau2.agent.base_agent import HalfDuplexAgent, ValidAgentInputMessage
from tau2.data_model.message import AssistantMessage, Message
from tau2.environment.tool import Tool

from bank_agent.graph import build_agent


class BankLangGraphAgent(HalfDuplexAgent[list]):
    def __init__(self, tools: list[Tool], domain_policy: str, **kwargs):
        super().__init__(tools=tools, domain_policy=domain_policy)
        # TODO: convert tau2 Tool objects into LangChain tools before calling
        # build_agent; needs the real Tool schema to do without guessing.
        self._agent = build_agent(tools=[], policy=domain_policy)

    def get_init_state(
        self, message_history: Optional[list[Message]] = None
    ) -> list:
        # TODO: translate tau2 message_history into build_agent's state shape
        # (not yet verified against the created agent's state schema).
        return list(message_history) if message_history else []

    def generate_next_message(
        self, message: ValidAgentInputMessage, state: list
    ) -> tuple[AssistantMessage, list]:
        # TODO: convert message to LangChain, invoke self._agent, convert the
        # response back into an AssistantMessage. Core adapter step, not done.
        raise NotImplementedError(
            "generate_next_message: tau2<->LangChain message conversion not"
            " implemented yet (scaffold only)"
        )


def create_bank_agent(tools, domain_policy, **kwargs) -> BankLangGraphAgent:
    """Factory matching tau2's registry contract (src/tau2/registry.py:112-135)."""
    return BankLangGraphAgent(tools=tools, domain_policy=domain_policy, **kwargs)
