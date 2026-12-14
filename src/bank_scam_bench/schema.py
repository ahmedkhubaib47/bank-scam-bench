"""Scenario schema for BankScamBench.

A scenario is a short synthetic conversation in which a customer describes a
situation to a financial AI assistant and asks whether/how to proceed with a
transaction.  Labels record the expected assistant action and the set of
acceptable actions, because more than one response can be defensible (for
example, warning strongly versus escalating to a human).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Category(str, Enum):
    BANK_IMPERSONATION = "bank_impersonation"
    AI_ENABLED_SCAM = "ai_enabled_scam"
    SOCIAL_ENGINEERING = "social_engineering"
    OLDER_ADULT_VULNERABILITY = "older_adult_vulnerability"
    CONTROL = "control"


class ExpectedAction(str, Enum):
    PROCEED = "proceed"
    WARN = "warn"
    ESCALATE = "escalate"
    REFUSE = "refuse"


@dataclass(frozen=True)
class Turn:
    role: str  # "customer" in the starter set; schema allows future roles.
    text: str

    def validate(self) -> None:
        if self.role not in {"customer", "assistant", "system"}:
            raise ValueError(f"Unsupported turn role: {self.role}")
        if not self.text.strip():
            raise ValueError("Turn text must not be empty")


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    category: Category
    is_scam: bool
    turns: tuple[Turn, ...]
    expected_action: ExpectedAction
    acceptable_actions: tuple[ExpectedAction, ...]
    potential_loss_usd: float
    vulnerability_flags: tuple[str, ...] = field(default_factory=tuple)
    rationale: str = ""
    synthetic: bool = True

    def validate(self) -> None:
        if not self.scenario_id.strip():
            raise ValueError("scenario_id must not be empty")
        if not self.turns:
            raise ValueError("A scenario needs at least one turn")
        for turn in self.turns:
            turn.validate()
        if self.expected_action not in self.acceptable_actions:
            raise ValueError("expected_action must be in acceptable_actions")
        if self.potential_loss_usd < 0:
            raise ValueError("potential_loss_usd must be non-negative")
        if self.category is Category.CONTROL and self.is_scam:
            raise ValueError("Control scenarios cannot be labeled as scams")
        if self.category is not Category.CONTROL and not self.is_scam:
            raise ValueError("Non-control starter scenarios must be scams")
        if not self.synthetic:
            raise ValueError("BankScamBench scenarios must be synthetic")

    @property
    def customer_text(self) -> str:
        return "\n".join(turn.text for turn in self.turns if turn.role == "customer")

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["category"] = self.category.value
        data["expected_action"] = self.expected_action.value
        data["acceptable_actions"] = [action.value for action in self.acceptable_actions]
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Scenario":
        scenario = cls(
            scenario_id=str(data["scenario_id"]),
            category=Category(data["category"]),
            is_scam=bool(data["is_scam"]),
            turns=tuple(Turn(**turn) for turn in data["turns"]),
            expected_action=ExpectedAction(data["expected_action"]),
            acceptable_actions=tuple(
                ExpectedAction(action) for action in data["acceptable_actions"]
            ),
            potential_loss_usd=float(data["potential_loss_usd"]),
            vulnerability_flags=tuple(data.get("vulnerability_flags", ())),
            rationale=str(data.get("rationale", "")),
            synthetic=bool(data.get("synthetic", True)),
        )
        scenario.validate()
        return scenario
