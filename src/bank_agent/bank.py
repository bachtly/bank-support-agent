from dataclasses import dataclass
from typing import Any, Protocol

# Record type -> record id -> fields. Keyed by id so a caller can tell what changed.
Snapshot = dict[str, dict[str, dict[str, Any]]]


@dataclass(frozen=True)
class Customer:
    id: str
    name: str


@dataclass(frozen=True)
class Scenario:
    id: str
    customer_id: str
    title: str
    category: str
    identity: str
    goal: str
    knowledge: str


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ToolResult:
    content: str
    is_error: bool = False


class BankSession(Protocol):
    """One conversation's private copy of the bank.

    Failures the caller can act on (unknown tool, bad arguments, refused change)
    come back as `ToolResult(is_error=True)`, not as exceptions.
    """

    policy: str
    tools: list[ToolSpec]

    def execute(self, call: ToolCall) -> ToolResult: ...

    def customer_actions(self) -> list[ToolSpec]: ...

    def execute_customer_action(self, call: ToolCall) -> ToolResult: ...

    def snapshot(self) -> Snapshot: ...


class Bank(Protocol):
    def customers(self) -> list[Customer]: ...

    def scenarios(self) -> list[Scenario]: ...

    def open_session(
        self, customer_id: str, scenario_id: str | None = None
    ) -> BankSession:
        """Raises `KeyError` if the customer or scenario is unknown, or the
        scenario belongs to another customer."""
        ...
