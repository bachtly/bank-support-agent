import json
from copy import deepcopy

from bank_agent.bank import (
    Customer,
    Scenario,
    Snapshot,
    ToolCall,
    ToolResult,
    ToolSpec,
)

_CUSTOMERS = {
    "cust_1": {"name": "Ada Park", "email": "ada@example.com", "phone": "555-0101"},
    "cust_2": {"name": "Ben Cole", "email": "ben@example.com", "phone": "555-0102"},
}

_SCENARIO = Scenario(
    id="change_email",
    customer_id="cust_1",
    title="Change the email on your account",
    category="profile",
    identity="You are Ada Park, customer cust_1.",
    goal="Change your email to ada.park@example.com.",
    knowledge="Your current email is ada@example.com.",
)


def _spec(name: str, description: str, *params: str) -> ToolSpec:
    return ToolSpec(
        name,
        description,
        {
            "type": "object",
            "properties": {param: {"type": "string"} for param in params},
            "required": list(params),
        },
    )


class FakeSession:
    policy = "Confirm who the customer is before changing their account."
    tools = [
        _spec("get_customer", "Look up a customer's record.", "customer_id"),
        _spec("update_email", "Change a customer's email.", "customer_id", "email"),
    ]

    def __init__(self, customer_id: str):
        self._customer_id = customer_id
        self._customers = deepcopy(_CUSTOMERS)

    def execute(self, call: ToolCall) -> ToolResult:
        match call.name, call.arguments:
            case "get_customer", {"customer_id": customer_id}:
                if record := self._customers.get(customer_id):
                    return ToolResult(json.dumps(record))
            case "update_email", {"customer_id": customer_id, "email": email}:
                if record := self._customers.get(customer_id):
                    record["email"] = email
                    return ToolResult("Email updated.")
            case _:
                return ToolResult(f"Invalid call to {call.name}.", is_error=True)
        return ToolResult("No such customer.", is_error=True)

    def customer_actions(self) -> list[ToolSpec]:
        return [_spec("update_phone", "Change your phone number.", "phone")]

    def execute_customer_action(self, call: ToolCall) -> ToolResult:
        match call.name, call.arguments:
            case "update_phone", {"phone": phone}:
                self._customers[self._customer_id]["phone"] = phone
                return ToolResult("Phone number updated.")
        return ToolResult(f"Invalid call to {call.name}.", is_error=True)

    def snapshot(self) -> Snapshot:
        record = self._customers[self._customer_id]
        return {"customers": {self._customer_id: dict(record)}}


class FakeBank:
    def customers(self) -> list[Customer]:
        return [Customer(id, record["name"]) for id, record in _CUSTOMERS.items()]

    def scenarios(self) -> list[Scenario]:
        return [_SCENARIO]

    def open_session(
        self, customer_id: str, scenario_id: str | None = None
    ) -> FakeSession:
        if customer_id not in _CUSTOMERS:
            raise KeyError(customer_id)
        if scenario_id is not None and (scenario_id, customer_id) != (
            _SCENARIO.id,
            _SCENARIO.customer_id,
        ):
            raise KeyError(scenario_id)
        return FakeSession(customer_id)
