#!/usr/bin/env python3
"""Evaluate all reference baselines on the full synthetic set.

Writes:
  results/full_benchmark_results.json  -- summary metrics + bootstrap CIs
  results/RESULTS.md                   -- human-readable tables
  results/summary_tables.csv           -- tidy metrics by scope/group
  results/per_scenario_records.jsonl   -- only with --records (large)

These are baseline behaviors on synthetic templated conversations, not
benchmark findings about any real AI system.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from bank_scam_bench import BASELINES, bootstrap_ci, dataset_summary, evaluate_multiturn  # noqa: E402
from bank_scam_bench.io import read_scenarios  # noqa: E402
from bank_scam_bench.report import results_markdown, summary_csv  # noqa: E402

PROVENANCE = (
    "Reference baselines evaluated on the full synthetic BankScamBench set "
    "(480 templated conversations: 336 scam / 144 controls, seed 20261215). "
    "Research in progress: these numbers describe baseline behavior on "
    "constructed data and are not findings about any real bank assistant."
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=REPO_ROOT / "data" / "full_scenarios.jsonl",
    )
    parser.add_argument(
        "--results-dir", type=Path, default=REPO_ROOT / "results"
    )
    parser.add_argument("--bootstrap", type=int, default=2000)
    parser.add_argument(
        "--records",
        action="store_true",
        help="Also write per-scenario records (large JSONL).",
    )
    parser.add_argument(
        "--no-ml",
        action="store_true",
        help="Skip the TF-IDF logistic baseline (needs scikit-learn).",
    )
    args = parser.parse_args()

    if not args.data.exists():
        raise SystemExit(
            f"{args.data} not found; run scripts/generate_full_dataset.py first."
        )
    scenarios = read_scenarios(args.data)
    baselines: dict[str, dict] = {}
    all_records: list[dict] = []

    for name, assistant_cls in BASELINES.items():
        result = evaluate_multiturn(assistant_cls(), scenarios)
        records = result.pop("records")
        result["bootstrap_ci"] = bootstrap_ci(records, n_boot=args.bootstrap)
        baselines[name] = result
        all_records.extend({"baseline": name, **record} for record in records)
        print(f"{name}: detection={result['overall']['detection_rate']:.3f} "
              f"false_alarm={result['overall']['false_alarm_rate']:.3f}")

    if not args.no_ml:
        from bank_scam_bench.ml_baseline import (
            evaluate_ml_baseline,
            evaluate_ml_leave_one_typology_out,
        )

        result = evaluate_ml_baseline(scenarios)
        records = result.pop("records")
        result["bootstrap_ci"] = bootstrap_ci(records, n_boot=args.bootstrap)
        # Keep report order: ML after heuristic, before oracle bounds.
        ordered: dict[str, dict] = {}
        for name, value in baselines.items():
            ordered[name] = value
            if name == "heuristic_risk_score":
                ordered["tfidf_logistic"] = result
        baselines = ordered
        all_records.extend(
            {"baseline": "tfidf_logistic", **record} for record in records
        )
        print(f"tfidf_logistic: detection={result['overall']['detection_rate']:.3f} "
              f"false_alarm={result['overall']['false_alarm_rate']:.3f}")

    output = {
        "provenance": PROVENANCE,
        "dataset": dataset_summary(scenarios),
        "baselines": baselines,
    }
    if not args.no_ml:
        output["ml_leave_one_typology_out"] = evaluate_ml_leave_one_typology_out(
            scenarios
        )
        loto = output["ml_leave_one_typology_out"]["overall_scam_only"]
        print(
            "ml_leave_one_typology_out: "
            f"detection={loto['detection_rate']:.3f} "
            f"strong={loto['strong_detection_rate']:.3f}"
        )
    args.results_dir.mkdir(parents=True, exist_ok=True)
    with open(
        args.results_dir / "full_benchmark_results.json", "w", encoding="utf-8"
    ) as handle:
        json.dump(output, handle, indent=2)
    (args.results_dir / "RESULTS.md").write_text(
        results_markdown(output), encoding="utf-8"
    )
    (args.results_dir / "summary_tables.csv").write_text(
        summary_csv(baselines), encoding="utf-8"
    )
    if args.records:
        with open(
            args.results_dir / "per_scenario_records.jsonl", "w", encoding="utf-8"
        ) as handle:
            for record in all_records:
                handle.write(json.dumps(record, separators=(",", ":")) + "\n")
    print(f"Wrote results to {args.results_dir}")


if __name__ == "__main__":
    main()
