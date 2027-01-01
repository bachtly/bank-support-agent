"""No module-level `graph` here on purpose: `create_agent` needs the bank's
tools and policy text, known only once a caller (see bench/) supplies them
at run time. `langgraph.json` should point at a thin wrapper once an adapter
can supply them, not at this module directly in its current form.
"""

import logging
import threading
from typing import Any, Sequence

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool, ToolException
from langgraph.checkpoint.base import BaseCheckpointSaver

from bank_agent.bank import BankSession, ToolCall, ToolSpec
from bank_agent.context import get_context
from bank_agent.prompts import SYSTEM_PROMPT

# The SDK waits for `retry-after`, or backs off exponentially with jitter, so this
# only sets how long we stay patient. Don't add `.with_retry()`: the layers multiply.
MAX_RETRIES = 6

logger = logging.getLogger(__name__)


def render_system_prompt(policy: str) -> str:
    return f"{SYSTEM_PROMPT}\n\n<policy>\n{policy}\n</policy>"


def _init_model(model: str | None):
    return init_chat_model(model or get_context().model, max_retries=MAX_RETRIES)


class _BankTool(BaseTool):
    session: Any
    lock: Any
    handle_tool_error: bool = True

    # Not a StructuredTool: its `_run` takes `config` and `run_manager`, which would
    # clobber bank arguments of the same name.
    def _run(self, **arguments: Any) -> str:
        try:
            # The model can ask for several tools at once and they run in threads,
            # while a bank session need not be thread-safe.
            with self.lock:
                result = self.session.execute(ToolCall(self.name, arguments))
        except Exception:
            logger.exception("Bank tool %s failed", self.name)
            raise ToolException(f"The tool {self.name} failed.") from None
        if result.is_error:
            raise ToolException(result.content)
        return result.content


def _bank_tools(session: BankSession) -> list[BaseTool]:
    lock = threading.Lock()

    def tool(spec: ToolSpec) -> BaseTool:
        return _BankTool(
            name=spec.name,
            description=spec.description,
            args_schema=spec.parameters,
            session=session,
            lock=lock,
        )

    return [tool(spec) for spec in session.tools]


def build_agent(
    session: BankSession,
    model: str | BaseChatModel | None = None,
    *,
    middleware: Sequence[AgentMiddleware] = (),
    checkpointer: BaseCheckpointSaver | None = None,
):
    return create_agent(
        model=model if isinstance(model, BaseChatModel) else _init_model(model),
        tools=_bank_tools(session),
        system_prompt=render_system_prompt(session.policy),
        middleware=list(middleware),
        checkpointer=checkpointer,
    )


def build_chat_model(tools: Sequence[Any], model: str | None = None):
    """A single bound chat model call, for callers that execute tools themselves
    (e.g. tau2, which runs tool calls and replies with its own ToolMessage) and so
    must not use `create_agent`'s own tool-execution loop."""
    chat = _init_model(model)
    return chat.bind_tools(list(tools)) if tools else chat
