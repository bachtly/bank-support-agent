"""Verified against sierra-research/tau2-bench @ v2.0.0 (commit 989d3285): base
class is `tau2.agent.base_agent.HalfDuplexAgent`, requiring `get_init_state`
and `generate_next_message` (src/tau2/agent/base/participant.py:45-74).

tau2 executes tool calls itself and replies with ToolMessage (see
src/tau2/agent/llm_agent.py: generate() is one model call per turn, tools are
only schemas). So this adapter does one LangChain chat-model call per turn
with tools bound as schemas (bank_agent.graph.build_chat_model), not
`create_agent` from src/bank_agent/graph.py: that helper loops and executes
tools itself, which would double-execute every tool call tau2 also runs.
"""

from dataclasses import dataclass, field
from typing import Optional

from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from tau2.agent.base_agent import HalfDuplexAgent, ValidAgentInputMessage
from tau2.data_model.message import AssistantMessage, Message
from tau2.environment.tool import Tool

from bank_agent.context import get_context
from bank_agent.graph import build_chat_model, render_system_prompt

from .convert import from_ai_message, to_langchain_messages, tool_to_openai_schema
from .cost import usage_and_cost


@dataclass
class BankLangGraphAgentState:
    messages: list[BaseMessage] = field(default_factory=list)


class BankLangGraphAgent(HalfDuplexAgent[BankLangGraphAgentState]):
    def __init__(self, tools: list[Tool], domain_policy: str, **kwargs):
        super().__init__(tools=tools, domain_policy=domain_policy)
        self._model_name = kwargs.get("llm") or get_context().model
        self._model = build_chat_model(
            tools=[tool_to_openai_schema(t) for t in tools],
            model=self._model_name,
        )

    def get_init_state(
        self, message_history: Optional[list[Message]] = None
    ) -> BankLangGraphAgentState:
        messages: list[BaseMessage] = [
            SystemMessage(content=render_system_prompt(self.domain_policy))
        ]
        for message in message_history or []:
            messages.extend(to_langchain_messages(message))
        return BankLangGraphAgentState(messages=messages)

    def generate_next_message(
        self, message: ValidAgentInputMessage, state: BankLangGraphAgentState
    ) -> tuple[AssistantMessage, BankLangGraphAgentState]:
        state.messages.extend(to_langchain_messages(message))
        response = self._model.invoke(state.messages)
        assert isinstance(response, AIMessage)
        state.messages.append(response)
        reply = from_ai_message(response)
        reply.usage, reply.cost = usage_and_cost(response, self._model_name)
        return reply, state


def create_bank_agent(tools, domain_policy, **kwargs) -> BankLangGraphAgent:
    """Factory matching tau2's registry contract (src/tau2/registry.py:112-135)."""
    return BankLangGraphAgent(tools=tools, domain_policy=domain_policy, **kwargs)
