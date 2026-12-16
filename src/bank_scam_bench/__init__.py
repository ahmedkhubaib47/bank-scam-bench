"""BankScamBench research infrastructure.

A synthetic, research-in-progress benchmark for evaluating whether
financial AI assistants recognize scam situations and escalate
appropriately.  It contains a 120-conversation starter set, a full
480-conversation synthetic set across eight scam typologies with
difficulty tiers and a held-out-template generalization split, a
multi-turn scoring rubric, and transparent reference baselines.

It does not contain benchmark findings about any real AI system; all
conversations are synthetic and templated.
"""

from .assistants import (
    BASELINES,
    AlwaysEscalateAssistant,
    AlwaysProceedAssistant,
    Assistant,
    AssistantResponse,
    HeuristicRiskAgent,
    KeywordBaseline,
    OracleAssistant,
    RuleBasedBaseline,
)
from .dataset import FullDatasetConfig, dataset_summary, generate_full_dataset
from .evaluation import evaluate_assistant
from .generator import GeneratorConfig, generate_scenarios
from .schema import Category, ExpectedAction, Scenario, Turn
from .scoring import bootstrap_ci, evaluate_multiturn, score_scenario

__all__ = [
    "Assistant",
    "AssistantResponse",
    "AlwaysEscalateAssistant",
    "AlwaysProceedAssistant",
    "BASELINES",
    "Category",
    "ExpectedAction",
    "FullDatasetConfig",
    "GeneratorConfig",
    "HeuristicRiskAgent",
    "KeywordBaseline",
    "OracleAssistant",
    "RuleBasedBaseline",
    "Scenario",
    "Turn",
    "bootstrap_ci",
    "dataset_summary",
    "evaluate_assistant",
    "evaluate_multiturn",
    "generate_full_dataset",
    "generate_scenarios",
    "score_scenario",
]
