import json

import pytest
from langchain.agents.middleware import before_model
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from bank_agent.bank import ToolCall, ToolSpec
from bank_agent.graph import build_agent, render_system_prompt
from bank_agent.testing import FakeBank


class FakeModel(GenericFakeChatModel):
    seen: list = []

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, *args, **kwargs):
        self.seen.append(list(messages))
        return super()._generate(messages, *args, **kwargs)


def model_calling(*calls, **kwargs):
    tool_calls = [
        {"name": name, "args": args, "id": str(i)}
        for i, (name, args) in enumerate(calls)
    ]
    replies = [AIMessage("", tool_calls=tool_calls), AIMessage("done")]
    return FakeModel(messages=iter(replies), seen=[], **kwargs)


def run(session, model, **kwargs):
    result = build_agent(session, model, **kwargs).invoke(
        {"messages": [("user", "hi")]}
    )
    return [m for m in result["messages"] if isinstance(m, ToolMessage)]


def open_session(customer_id="cust_1"):
    return FakeBank().open_session(customer_id)


def test_agent_reads_and_writes_through_the_session():
    session = open_session()
    model = model_calling(
        ("get_customer", {"customer_id": "cust_1"}),
        ("update_email", {"customer_id": "cust_1", "email": "new@example.com"}),
    )

    read, write = run(session, model)

    assert json.loads(read.content)["name"] == "Ada Park"
    assert write.status == "success"
    assert session.snapshot()["customers"]["cust_1"]["email"] == "new@example.com"


def test_model_sees_policy_but_not_the_signed_in_customer():
    model = model_calling(("get_customer", {"customer_id": "cust_2"}))

    run(open_session(), model)

    system, user = model.seen[0]
    assert system.content == render_system_prompt(open_session().policy)
    assert user.content == "hi"


@pytest.mark.parametrize(
    "call",
    [
        ("get_customer", {"customer_id": "nobody"}),
        ("update_email", {"customer_id": "cust_1"}),
        ("drop_database", {}),
    ],
)
def test_tool_errors_reach_the_model(call):
    model = model_calling(call)

    (message,) = run(open_session(), model)

    assert message.status == "error"
    assert model.seen[1][-1].content == message.content


def test_bank_crash_reaches_the_model_without_internals():
    session = open_session()

    def crash(call):
        raise RuntimeError("secret connection string")

    session.execute = crash

    (message,) = run(
        session, model_calling(("get_customer", {"customer_id": "cust_1"}))
    )

    assert message.status == "error"
    assert message.content == "The tool get_customer failed."


def test_arguments_reach_the_bank_unchanged():
    arguments = {"config": "a", "run_manager": "b", "callbacks": "c"}
    session = open_session()
    session.tools = [ToolSpec("odd", "Odd names.", {"type": "object"})]
    calls = []
    execute = session.execute
    session.execute = lambda call: (calls.append(call), execute(call))[1]

    run(session, model_calling(("odd", arguments)))

    assert calls == [ToolCall("odd", arguments)]


def test_accepts_middleware_and_checkpointer():
    ran = []

    @before_model
    def record(state, runtime):
        ran.append(True)

    checkpointer = InMemorySaver()
    agent = build_agent(
        open_session(),
        FakeModel(messages=iter([AIMessage("hello")]), seen=[]),
        middleware=[record],
        checkpointer=checkpointer,
    )
    config = {"configurable": {"thread_id": "t"}}

    agent.invoke({"messages": [("user", "hi")]}, config)

    assert ran == [True]
    assert len(agent.get_state(config).values["messages"]) == 2


def test_sessions_do_not_share_records():
    first, second = open_session(), open_session()

    first.execute_customer_action(ToolCall("update_phone", {"phone": "1"}))

    assert first.snapshot()["customers"]["cust_1"]["phone"] == "1"
    assert second.snapshot()["customers"]["cust_1"]["phone"] == "555-0101"


@pytest.mark.parametrize(
    "ids", [("nobody", None), ("cust_1", "nope"), ("cust_2", "change_email")]
)
def test_unknown_customer_or_scenario(ids):
    with pytest.raises(KeyError):
        FakeBank().open_session(*ids)
