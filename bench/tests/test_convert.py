from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.messages import ToolMessage as LCToolMessage
from tau2.data_model.message import AssistantMessage, ToolCall, ToolMessage, UserMessage
from tau2.environment.tool import as_tool

from tau2_adapter.convert import (
    from_ai_message,
    to_langchain_messages,
    tool_to_openai_schema,
)


def test_user_message_becomes_human_message():
    [msg] = to_langchain_messages(UserMessage.text("hi there"))
    assert isinstance(msg, HumanMessage)
    assert msg.content == "hi there"


def test_assistant_message_round_trips_tool_calls():
    tau2_msg = AssistantMessage.text(
        "", tool_calls=[ToolCall(id="call_1", name="get_customer", arguments={"id": 1})]
    )
    [lc_msg] = to_langchain_messages(tau2_msg)
    assert isinstance(lc_msg, AIMessage)
    [tc] = lc_msg.tool_calls
    assert tc["name"] == "get_customer"
    assert tc["args"] == {"id": 1}
    assert tc["id"] == "call_1"


def test_tool_message_carries_call_id_and_content():
    [msg] = to_langchain_messages(ToolMessage(id="call_1", role="tool", content="ok"))
    assert isinstance(msg, LCToolMessage)
    assert msg.tool_call_id == "call_1"
    assert msg.content == "ok"


def test_tool_message_error_is_prefixed():
    [msg] = to_langchain_messages(
        ToolMessage(id="call_1", role="tool", content="boom", error=True)
    )
    assert msg.content == "Error: boom"


def test_from_ai_message_converts_tool_calls_back_to_tau2():
    ai_msg = AIMessage(
        content="checking",
        tool_calls=[{"name": "get_customer", "args": {"id": 1}, "id": "call_1"}],
    )
    tau2_msg = from_ai_message(ai_msg)
    assert isinstance(tau2_msg, AssistantMessage)
    assert tau2_msg.content == "checking"
    assert tau2_msg.tool_calls == [
        ToolCall(id="call_1", name="get_customer", arguments={"id": 1})
    ]


def test_from_ai_message_handles_content_blocks():
    ai_msg = AIMessage(content=[{"type": "text", "text": "hello"}])
    tau2_msg = from_ai_message(ai_msg)
    assert tau2_msg.content == "hello"


def test_tool_to_openai_schema_matches_tau2_tool():
    def get_customer(customer_id: str) -> dict:
        """Look up a customer.

        Args:
            customer_id: The customer's id.
        """
        return {}

    schema = tool_to_openai_schema(as_tool(get_customer))
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "get_customer"
    assert "customer_id" in schema["function"]["parameters"]["properties"]
