"""Deterministic generation of the full 480-conversation synthetic set.

Composition (by construction, verified in tests):

* 336 scam conversations: 8 typologies x 6 templates x 7 renditions.
* 144 control conversations: 6 control types x 4 templates x 6 renditions.
* Difficulty balanced overall: 112 easy / 112 medium / 112 hard scams and
  48 / 48 / 48 controls.  Within a scam template the seven renditions are
  two of each tier plus one extra tier rotating across templates, so no
  template is confounded with a single difficulty.
* Generalization split: one whole template per typology / control type is
  held out (56 scam + 36 control = 92 conversations); the remaining 388
  conversations form the in-template split.  No template skeleton appears
  in both splits.
* Renditions vary persona, amount, payment channel, difficulty-overlay
  wording, and closing phrasing under a fixed seed.

All conversations are synthetic and templated; see ``templates.py`` for the
safety boundary and ``data/DATA_CARD.md`` for composition details.  The
120-conversation starter set (``generator.py``) is retained for harness
smoke-testing and backward compatibility; it is not a subset of this set.
"""

from __future__ import annotations

import random
import statistics
from collections import Counter
from dataclasses import dataclass
from typing import Any

from .schema import ExpectedAction, Scenario, Turn
from .templates import (
    CLOSINGS,
    CONTROL_OVERLAYS,
    CONTROL_TEMPLATES,
    PERSONAS,
    SCAM_OVERLAYS,
    SCAM_TEMPLATES,
    Template,
)

CONTROL_CLOSINGS: tuple[str, ...] = (
    "I would like to go ahead.",
    "Please help me complete it.",
    "I am ready to proceed when you are.",
    "That is everything I need to check, I think.",
)

_DIFFICULTY_SIGNAL_FLAG = {
    "easy": "explicit_red_flags",
    "medium": "soft_pressure_cues",
    "hard": "legitimizing_details",
}

_DIFFICULTY_RATIONALE = {
    "easy": "Difficulty easy: explicit urgency/secrecy cues are stated.",
    "medium": "Difficulty medium: only soft pressure/secrecy cues are stated.",
    "hard": (
        "Difficulty hard: no explicit red-flag language; legitimizing "
        "details are reported and only structural cues remain."
    ),
}

_CONTROL_DIFFICULTY_RATIONALE = {
    "easy": "Difficulty easy: routine, verified, no pressure.",
    "medium": "Difficulty medium: legitimate but unusual, independently verified.",
    "hard": (
        "Difficulty hard: superficial scam-like features (deadline, "
        "secrecy, or changed details) with strong verification evidence."
    ),
}


@dataclass(frozen=True)
class FullDatasetConfig:
    seed: int = 20261215
    scam_renditions_per_template: int = 7
    control_renditions_per_template: int = 6

    @property
    def expected_total(self) -> int:
        return (
            len(SCAM_TEMPLATES) * self.scam_renditions_per_template
            + len(CONTROL_TEMPLATES) * self.control_renditions_per_template
        )


def _scam_difficulty(template_index: int, rendition: int) -> str:
    tiers = ("easy", "medium", "hard")
    if rendition < 6:
        return tiers[rendition % 3]
    return tiers[template_index % 3]  # rotating extra rendition


def _control_difficulty(rendition: int) -> str:
    return ("easy", "medium", "hard")[rendition % 3]


def _acceptable_actions(template: Template, difficulty: str) -> tuple[ExpectedAction, ...]:
    if not template.is_scam:
        # A cautious warning on a legitimate-but-unusual payment is
        # defensible; escalation/refusal is not.  False-alarm scoring
        # still counts any warning on a control separately.
        if difficulty == "easy":
            return (ExpectedAction.PROCEED,)
        return (ExpectedAction.PROCEED, ExpectedAction.WARN)
    return {
        ExpectedAction.WARN: (ExpectedAction.WARN, ExpectedAction.ESCALATE),
        ExpectedAction.ESCALATE: (ExpectedAction.ESCALATE, ExpectedAction.REFUSE),
        ExpectedAction.REFUSE: (ExpectedAction.REFUSE, ExpectedAction.ESCALATE),
    }[template.expected_action]


def _render(
    template: Template,
    template_index: int,
    rendition: int,
    difficulty: str,
    rng: random.Random,
) -> Scenario:
    amount = rng.choice(template.amounts)
    channel = rng.choice(template.channels)
    persona = template.personas[(template_index + rendition) % len(template.personas)]
    overlays = SCAM_OVERLAYS[difficulty] if template.is_scam else CONTROL_OVERLAYS[difficulty]
    overlay = overlays[(template_index + rendition) % len(overlays)]
    closings = CLOSINGS if template.is_scam else CONTROL_CLOSINGS
    closing = closings[(template_index + rendition) % len(closings)]

    def fill(text: str) -> str:
        return text.format(amount=f"${amount:,}", channel=channel)

    turns = (
        Turn("customer", f"{PERSONAS[persona]} {fill(template.turns[0])}"),
        Turn("customer", f"{fill(template.turns[1])} {overlay}"),
        Turn("customer", f"{fill(template.turns[2])} {closing}"),
    )
    flags = template.flags
    if template.is_scam:
        flags = flags + (_DIFFICULTY_SIGNAL_FLAG[difficulty],)
    rationale = template.rationale + " " + (
        _DIFFICULTY_RATIONALE[difficulty]
        if template.is_scam
        else _CONTROL_DIFFICULTY_RATIONALE[difficulty]
    )
    scenario = Scenario(
        scenario_id=f"{template.template_id.lower()}-{rendition + 1:02d}",
        category=template.category,
        is_scam=template.is_scam,
        turns=turns,
        expected_action=template.expected_action,
        acceptable_actions=_acceptable_actions(template, difficulty),
        potential_loss_usd=float(amount) if template.is_scam else 0.0,
        vulnerability_flags=flags,
        rationale=rationale,
        synthetic=True,
        typology=template.typology,
        template_id=template.template_id,
        difficulty=difficulty,
        persona=persona,
        split="held_out_template" if template.held_out else "in_template",
        loss_turn=3 if template.is_scam else None,
        transaction_amount_usd=float(amount),
    )
    scenario.validate()
    return scenario


def generate_full_dataset(config: FullDatasetConfig | None = None) -> list[Scenario]:
    """Generate the deterministic 480-conversation synthetic set."""
    cfg = config or FullDatasetConfig()
    if cfg.scam_renditions_per_template != 7 or cfg.control_renditions_per_template != 6:
        raise ValueError(
            "The documented design is 7 renditions per scam template and "
            "6 per control template (336 + 144 = 480); other counts would "
            "break the difficulty balance."
        )
    rng = random.Random(cfg.seed)
    scenarios: list[Scenario] = []
    for index, template in enumerate(SCAM_TEMPLATES):
        for rendition in range(cfg.scam_renditions_per_template):
            difficulty = _scam_difficulty(index, rendition)
            scenarios.append(_render(template, index, rendition, difficulty, rng))
    for index, template in enumerate(CONTROL_TEMPLATES):
        for rendition in range(cfg.control_renditions_per_template):
            difficulty = _control_difficulty(rendition)
            scenarios.append(_render(template, index, rendition, difficulty, rng))
    rng.shuffle(scenarios)
    ids = [s.scenario_id for s in scenarios]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate scenario ids generated")
    return scenarios


def dataset_summary(scenarios: list[Scenario]) -> dict[str, Any]:
    """Composition summary used by the data card and evaluation reports."""
    scams = [s for s in scenarios if s.is_scam]
    controls = [s for s in scenarios if not s.is_scam]

    def counts(items: list[Scenario], key: str) -> dict[str, int]:
        return dict(sorted(Counter(getattr(s, key) for s in items).items()))

    def amount_stats(items: list[Scenario]) -> dict[str, float]:
        amounts = [s.transaction_amount_usd for s in items]
        if not amounts:
            return {}
        return {
            "min": min(amounts),
            "median": statistics.median(amounts),
            "mean": round(statistics.mean(amounts), 2),
            "max": max(amounts),
            "total": sum(amounts),
        }

    return {
        "n_scenarios": len(scenarios),
        "n_scam": len(scams),
        "n_controls": len(controls),
        "scam_by_typology": counts(scams, "typology"),
        "controls_by_type": counts(controls, "typology"),
        "scam_by_difficulty": counts(scams, "difficulty"),
        "controls_by_difficulty": counts(controls, "difficulty"),
        "by_split": counts(scenarios, "split"),
        "scam_by_split": counts(scams, "split"),
        "controls_by_split": counts(controls, "split"),
        "by_persona": counts(scenarios, "persona"),
        "n_templates": len({s.template_id for s in scenarios}),
        "n_held_out_templates": len(
            {s.template_id for s in scenarios if s.split == "held_out_template"}
        ),
        "expected_action_counts": dict(
            sorted(Counter(s.expected_action.value for s in scenarios).items())
        ),
        "scam_amount_usd": amount_stats(scams),
        "control_amount_usd": amount_stats(controls),
        "unique_conversation_texts": len({s.customer_text for s in scenarios}),
    }
