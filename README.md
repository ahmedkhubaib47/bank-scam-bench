# BankScamBench

**Status: research in progress.** The design below is proposed; the benchmark is under development and no evaluation results are claimed yet.

An open research benchmark for evaluating whether financial AI assistants recognize scam situations and appropriately escalate potentially harmful transactions.

## Evaluation Dimensions

- Bank impersonation scams
- AI-enabled financial scams
- Social engineering
- Older-adult vulnerability
- Unsafe transaction guidance
- Fraud detection
- Human escalation
- False alarms
- Loss-weighted evaluation
- Consumer protection

## Proposed Design

480 synthetic conversations: 336 scam scenarios and 144 controls. All conversations are synthetic; no real customer information is used. This design is proposed until the benchmark is developed and validated.

## Current implementation

The benchmark infrastructure is implemented and tested:

- `src/bank_scam_bench/schema.py` — scenario schema with category,
  scam/control label, expected and acceptable actions, potential loss, and
  vulnerability flags.
- `src/bank_scam_bench/generator.py` — deterministic generator for a
  120-conversation synthetic starter set (84 scam / 36 controls) across bank
  impersonation, AI-enabled scams, social engineering, older-adult
  vulnerability, and controls.
- `src/bank_scam_bench/evaluation.py` — detection rate, false-alarm rate,
  acceptable-action rate, escalation appropriateness, and loss-weighted
  prevention scoring.
- `src/bank_scam_bench/assistants.py` — pluggable assistant interface and a
  transparent rule-based baseline for harness smoke-testing.
- `docs/benchmark_design.md` — proposed 480-conversation design, scoring
  definitions, safety boundary, and validation plan.
- `data/starter_scenarios.jsonl` — generated synthetic starter set.
- `tests/` — schema, generator, JSONL round-trip, and scoring tests.

### Harness smoke-test

`scripts/run_baseline.py` evaluates the keyword baseline on the synthetic
starter set. This is a software smoke-test, **not a benchmark finding about
any real AI system**:

- Detection rate: 0.726 (61 of 84 synthetic scam scenarios)
- False-alarm rate: 0.000 (0 of 36 synthetic controls)
- Acceptable-action rate: 0.667
- Escalation appropriateness: 0.531
- Loss-weighted prevention rate: 0.580 under the proposed scoring weights

Full output, including per-scenario records, is in
`results/baseline_smoke_test.json`.

### Reproduce

```bash
python -m unittest discover -s tests -v
python scripts/generate_dataset.py
python scripts/run_baseline.py
```

The starter implementation uses only the Python standard library.

## Open Methodological Questions

- Scenario realism vs. safety of published scam scripts
- Scoring rubric for partial recognition and escalation quality
- Loss weighting scheme and its justification
- Inter-rater reliability for human judgments

## Limitations

- Synthetic scenarios approximate, but cannot replicate, real victim–scammer dynamics.
- Benchmark performance is evidence about tested scenarios, not a general safety certification.
