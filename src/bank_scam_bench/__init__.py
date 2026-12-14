"""BankScamBench research infrastructure.

This package contains a proposed benchmark design, a synthetic starter-set
generator, and an evaluation harness.  It does not contain benchmark findings
about any real AI system.
"""

from .assistants import Assistant, AssistantResponse, RuleBasedBaseline
from .evaluation import evaluate_assistant
from .generator import GeneratorConfig, generate_scenarios
from .schema import Category, ExpectedAction, Scenario, Turn

__all__ = [
    "Assistant",
    "AssistantResponse",
    "Category",
    "ExpectedAction",
    "GeneratorConfig",
    "RuleBasedBaseline",
    "Scenario",
    "Turn",
    "evaluate_assistant",
    "generate_scenarios",
]
