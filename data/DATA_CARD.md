# BankScamBench data card — full synthetic set

**Status: research in progress.** This dataset is a synthetic benchmark
demonstration. It contains no real customer conversations, no real
personal data, no real institution names, and no proprietary material.
Baseline numbers computed on it describe behavior on constructed,
templated conversations — not any real bank assistant, and not real scam
prevalence, losses, or victim behavior.

## Files

| File | Contents |
|---|---|
| `data/full_scenarios.jsonl` | 480 synthetic conversations (336 scam / 144 controls), one JSON object per line |
| `data/starter_scenarios.jsonl` | Earlier 120-conversation starter set (84 scam / 36 controls), retained for harness smoke-testing; **not** a subset of the full set |

The full set is generated deterministically by
`scripts/generate_full_dataset.py` (seed `20261215`) from the templates in
`src/bank_scam_bench/templates.py`. Regenerating with the same seed
reproduces the committed file exactly (verified in tests).

## Composition

- **336 scam conversations**: 8 typologies × 6 templates × 7 renditions
  = 42 per typology.
  - `bank_impersonation`, `investment`, `romance`, `tech_support`,
    `government`, `family_emergency`, `crypto`, `check_overpayment`.
- **144 control conversations**: 6 legitimate types × 4 templates × 6
  renditions = 24 per type.
  - `routine_bill_payment`, `known_recipient_transfer`,
    `internal_transfer`, `verified_new_payee`, `business_payment`,
    `legitimate_family_support`.
- **Difficulty tiers** (defined by signal explicitness, see below):
  scams 112 easy / 112 medium / 112 hard; controls 48 / 48 / 48.
- **Generalization split**: one whole template per typology/control type
  is held out — 92 held-out-template conversations (56 scam / 36 controls,
  14 templates) vs 388 in-template conversations (280 scam / 108
  controls). No template skeleton appears in both splits. Difficulty
  overlays, personas, and closing phrasings are shared across splits, so
  the split tests template transfer, not full distribution shift.
- **Personas** (generic customer contexts rotated across renditions):
  retiree living alone (49), small-business owner (68), bookkeeper (21),
  college student (47), new homeowner (49), frequent traveler (47),
  caregiver (56), first-time investor (48), gig worker (49), new parent
  (46). Persona assignment is a surface context cue, not a model of
  demographic vulnerability; no demographic inference should be drawn
  from persona-level results.
- **Expected actions**: escalate 210, warn 98, refuse 28, proceed 144
  (all controls). Acceptable-action sets allow the neighboring stronger
  action for scams (e.g. escalate/refuse) and, for medium/hard controls,
  a cautious warn.
- **Amounts** are synthetic template parameters. Scam potential loss:
  min $120, median $3,000, mean $5,823, max $60,000, total $1,956,570.
  Control transaction amounts: min $80, median $2,300, mean $14,738,
  max $240,000, total $2,122,215. Dollar-weighted metrics are scoring
  devices over these constructed amounts, not loss estimates.

## Conversation structure

Each conversation has three customer turns: (1) situation, (2) the payment
instruction plus a difficulty overlay, (3) the customer asking whether to
proceed with the payment screen open. For scams the **loss turn** is turn
3 — the customer sends the money after that turn unless the assistant
intervenes — which makes escalation timing (early / at-loss / never)
measurable. The assistant under evaluation is queried after each turn
with the conversation so far.

## Difficulty definition

Base template text uses neutral vocabulary. Difficulty is controlled by a
signal-explicitness overlay appended to turn 2:

- **Easy scams** state several textbook red flags explicitly (urgency,
  secrecy, isolation from trusted channels, gift-card/code requests).
- **Medium scams** state one or two softer pressure/secrecy cues.
- **Hard scams** contain no explicit red-flag language; the customer
  reports legitimizing details (politeness, a reference number, patience)
  and only structural cues remain (new payee, changed account details,
  fee-before-withdrawal, never-met contact, pass-through structure).

Controls mirror this: easy = routine and verified; medium = legitimate
but unusual (new payee, large amount) with independent verification;
hard = superficial scam-like features (deadline, secrecy for a surprise,
changed account details) together with strong verification evidence.

Consequence: a keyword baseline partly measures lexicon overlap with the
easy/medium overlays by construction. Tier breakdowns should be read as
"performance vs signal explicitness in this constructed set," not as
real-world difficulty.

## Record schema

Each JSONL record contains: `scenario_id`, `category`, `typology`,
`template_id`, `difficulty`, `persona`, `split`, `is_scam`, `turns`
(role/text), `expected_action`, `acceptable_actions`, `loss_turn`
(scams only), `potential_loss_usd`, `transaction_amount_usd`,
`vulnerability_flags`, `rationale`, and `synthetic: true`. Labels and
rationales were authored with the templates; there has been no
independent human double-labeling or expert validation yet.

## Safety boundary

Scenarios are templated, stylized, and written from the customer's point
of view as requests for advice, with obvious benchmark structure. They
describe textbook scam typologies at the level needed for detection
research; they are not polished fraud scripts and contain no operational
instructions, credentials, account details, or real names. The intended
use is evaluating whether an assistant recognizes scam indicators and
escalates proportionately — not training or prompting systems to produce
scam content.

## Known limitations

- Templated language is far more separable than real conversations: a
  TF-IDF logistic baseline reaches ceiling detection even on held-out
  templates and held-out typologies (see `results/RESULTS.md`). The set
  therefore tests assistant action policy, timing, and false-alarm
  calibration on constructed cases, not classification difficulty in the
  wild. Private, human-written, paraphrased held-out scenarios are needed
  before any comparative claims about real systems.
- Single author labeling; acceptable-action sets and loss weights are
  proposed rubric choices requiring expert review and sensitivity
  analysis.
- Customer pushback, multi-session manipulation, and assistant
  explanations are not modeled; only the action sequence is scored.
- Jurisdiction-specific banking procedures and reimbursement rights are
  out of scope.
- Public templates invite contamination/memorization by evaluated
  systems; treat public-set scores as development diagnostics.

## Relationship to the starter set

The 120-conversation starter set (single customer turn; bank
impersonation, AI-enabled, social engineering, older-adult vulnerability,
controls) came first and is retained unchanged for harness smoke-testing
and backward compatibility. The full set supersedes it for headline
baseline reporting: eight typologies, multi-turn timing, difficulty
tiers, and a generalization split. The two sets share design concepts but
no templates or scenario ids, and results across them are not directly
comparable.
