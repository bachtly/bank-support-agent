"""Adapter: tau2 HalfDuplexAgent that delegates to our LangChain agent.

Verified against sierra-research/tau2-bench @ v2.0.0
(commit 989d3285ae669e49503324bdb9981bf14fccedeb):

- Base class: `tau2.agent.base_agent.HalfDuplexAgent`
  (src/tau2/agent/base_agent.py:52-86). Constructor takes
  `(tools: list[Tool], domain_policy: str)` (base_agent.py:70-73).
- Required methods, from `HalfDuplexParticipant`
  (src/tau2/agent/base/participant.py:29-74):
    - `get_init_state(self, message_history=None) -> StateType`
    - `generate_next_message(self, message, state) -> tuple[OutputMessage, StateType]`
  where `message` is `UserMessage | ToolMessage | MultiToolMessage`
  (base_agent.py:29) and the returned message must be an `AssistantMessage`
  (base_agent.py:17-24, 53).

This module intentionally does not implement the message/tool conversion
yet: doing so without running the real tau2 message types would mean
guessing at their exact fields.
"""

from typing import Optional

from tau2.agent.base_agent import HalfDuplexAgent, ValidAgentInputMessage
from tau2.data_model.message import AssistantMessage, Message
from tau2.environment.tool import Tool

from bank_agent.graph import build_agent


class BankLangGraphAgent(HalfDuplexAgent[list]):
    """Wraps our LangChain v1 agent so tau2 can drive it."""

    def __init__(self, tools: list[Tool], domain_policy: str, **kwargs):
        super().__init__(tools=tools, domain_policy=domain_policy)
        # TODO: convert tau2 `Tool` objects (src/tau2/environment/tool.py)
        # into LangChain tools before calling build_agent. Needs the real
        # Tool schema to do without guessing.
        self._agent = build_agent(tools=[], policy=domain_policy)

    def get_init_state(
        self, message_history: Optional[list[Message]] = None
    ) -> list:
        # TODO: translate tau2 message_history into whatever state shape
        # build_agent's LangGraph agent expects (messages list, most likely,
        # but not yet verified against the created agent's state schema).
        return list(message_history) if message_history else []

    def generate_next_message(
        self, message: ValidAgentInputMessage, state: list
    ) -> tuple[AssistantMessage, list]:
        # TODO: this is the core adapter step and is not implemented yet.
        # It needs to:
        #   1. convert `message` (UserMessage | ToolMessage | MultiToolMessage)
        #      into LangChain message(s) and append to `state`,
        #   2. invoke self._agent with that state,
        #   3. convert the LangChain response back into an AssistantMessage
        #      (tau2.data_model.message.AssistantMessage), including any
        #      tool calls, and return the updated state.
        raise NotImplementedError(
            "generate_next_message: tau2<->LangChain message conversion not"
            " implemented yet (scaffold only)"
        )


def create_bank_agent(tools, domain_policy, **kwargs) -> BankLangGraphAgent:
    """Factory function matching tau2's registry contract:
    factory(tools, domain_policy, **kwargs) -> agent instance
    (src/tau2/registry.py:112-135).
    """
    return BankLangGraphAgent(tools=tools, domain_policy=domain_policy, **kwargs)
