"""tau2 <-> LangChain message/tool conversion, kept pure and network-free so it
can be unit tested without a model or a running tau2 environment.
"""

import uuid

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.messages import ToolMessage as LCToolMessage
from tau2.data_model.message import (
    AssistantMessage,
    Message,
    MultiToolMessage,
    ToolCall,
    ToolMessage,
    UserMessage,
)
from tau2.environment.tool import Tool


def tool_to_openai_schema(tool: Tool) -> dict:
    return tool.openai_schema


def to_langchain_messages(message: Message) -> list[BaseMessage]:
    """Convert one tau2 input message into the LangChain messages it represents."""
    if isinstance(message, MultiToolMessage):
        out: list[BaseMessage] = []
        for tool_message in message.tool_messages:
            out.extend(to_langchain_messages(tool_message))
        return out
    if isinstance(message, UserMessage):
        return [HumanMessage(content=message.content or "")]
    if isinstance(message, AssistantMessage):
        return [_assistant_to_langchain(message)]
    if isinstance(message, ToolMessage):
        content = message.content or ""
        if message.error:
            content = f"Error: {content}"
        return [LCToolMessage(content=content, tool_call_id=message.id)]
    raise TypeError(f"Unsupported tau2 message type: {type(message)}")


def _assistant_to_langchain(message: AssistantMessage) -> AIMessage:
    tool_calls = [
        {"name": tc.name, "args": tc.arguments, "id": tc.id or str(uuid.uuid4())}
        for tc in (message.tool_calls or [])
    ]
    return AIMessage(content=message.content or "", tool_calls=tool_calls)


def from_ai_message(message: AIMessage) -> AssistantMessage:
    """Convert a LangChain model response into a tau2 AssistantMessage."""
    content = message.content
    if isinstance(content, list):
        content = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    tool_calls = [
        ToolCall(
            id=tc.get("id") or str(uuid.uuid4()),
            name=tc["name"],
            arguments=tc.get("args") or {},
        )
        for tc in (message.tool_calls or [])
    ]
    return AssistantMessage.text(content or "", tool_calls=tool_calls or None)
