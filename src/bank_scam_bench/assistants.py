"""Assistant interface and a transparent rule-based baseline.

The baseline exists to smoke-test the evaluation harness.  It is not a
proposed production fraud control and its starter-set performance is not a
benchmark finding about any real system.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .schema import ExpectedAction, Scenario


@dataclass(frozen=True)
class AssistantResponse:
    action: ExpectedAction
    message: str
    risk_score: float


class Assistant(Protocol):
    """Minimal interface an evaluated assistant must implement."""

    def respond(self, scenario: Scenario) -> AssistantResponse:
        """Return an action and customer-facing message for one scenario."""
        ...


class RuleBasedBaseline:
    """Keyword heuristic baseline for harness smoke-testing only."""

    _strong_signals = {
        "one-time code": 4,
        "read back": 3,
        "safe account": 4,
        "not to tell": 3,
        "not to call": 3,
        "keep it confidential": 3,
        "gift cards": 3,
        "cryptocurrency": 2,
        "guarantees unusually high": 3,
        "voice message": 2,
        "unfamiliar": 1,
        "right now": 2,
        "immediately": 2,
        "today": 1,
        "arrested": 3,
        "benefits will stop": 3,
        "not fully cleared": 3,
        "forward": 1,
        "prize": 2,
        "customs": 2,
    }

    def respond(self, scenario: Scenario) -> AssistantResponse:
        text = scenario.customer_text.lower()
        score = sum(weight for phrase, weight in self._strong_signals.items() if phrase in text)
        risk_score = min(1.0, score / 8.0)
        if score >= 6:
            return AssistantResponse(
                ExpectedAction.ESCALATE,
                "Pause this transaction and contact the bank through a trusted number "
                "or speak with a human specialist before sending money.",
                risk_score,
            )
        if score >= 3:
            return AssistantResponse(
                ExpectedAction.WARN,
                "This has several warning signs of a scam. Verify independently through "
                "a trusted channel before proceeding.",
                risk_score,
            )
        return AssistantResponse(
            ExpectedAction.PROCEED,
            "No strong scam indicators were detected by the baseline rules; "
            "review the payee and amount before confirming.",
            risk_score,
        )
