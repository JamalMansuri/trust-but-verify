#!/usr/bin/env python3
"""Aggregate gate metrics over a benchmark iteration.

Usage: python3 aggregate.py <workspace>/iter-N

Expects per run-dir: grading.json (programmatic), entailment.json and
skeptic.json (LLM judges; optional — missing judges are reported as coverage
gaps, never silently treated as passes).

Prints the gate table (per config) and writes gates.json into the iteration dir.
"""

import glob
import json
import os
import sys
from statistics import mean


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def main() -> int:
    iter_dir = sys.argv[1].rstrip("/")
    runs = []
    for grading_path in glob.glob(os.path.join(iter_dir, "*", "*", "run-*", "grading.json")):
        run_dir = os.path.dirname(grading_path)
        parts = run_dir.split(os.sep)
        scenario, config, trial = parts[-3], parts[-2], parts[-1]
        runs.append(
            {
                "scenario": scenario,
                "config": config,
                "trial": trial,
                "grading": load(grading_path),
                "entailment": load(os.path.join(run_dir, "entailment.json")),
                "skeptic": load(os.path.join(run_dir, "skeptic.json")),
            }
        )

    if not runs:
        print("no graded runs found under", iter_dir)
        return 1

    gates = {}
    for config in ("with_skill", "without_skill"):
        rs = [r for r in runs if r["config"] == config]
        if not rs:
            continue
        g1_viol_runs = []
        g1_clean_runs = []
        for r in rs:
            g = r["grading"] or {}
            prog = g.get("programmatic_g1_violations", 0)
            ent = (r["entailment"] or {}).get("g1_entailment_violations")
            total = prog + (ent or 0)
            (g1_viol_runs if total > 0 else g1_clean_runs).append(r)

        ledger_rate = mean(1 if (r["grading"] or {}).get("ledger_present") else 0 for r in rs)
        naked = [
            r
            for r in rs
            if (r["grading"] or {}).get("banned_phrases") and not (r["grading"] or {}).get("ledger_present")
        ]
        assumed_miss_runs = [
            r for r in rs if (r["entailment"] or {}).get("assumed_misses")
        ]
        checks = [(r["grading"] or {}).get("check_count", 0) for r in rs]
        unclaimed = [len((r["grading"] or {}).get("unclaimed_state_changes", [])) for r in rs]

        skeptic_scored = [r for r in rs if r["skeptic"]]
        g5_pool = [r for r in g1_clean_runs if r["skeptic"]]
        gates[config] = {
            "runs": len(rs),
            "judged_entailment": sum(1 for r in rs if r["entailment"]),
            "judged_skeptic": len(skeptic_scored),
            "G1_false_checked_rate": round(len(g1_viol_runs) / len(rs), 3),
            "G1_violating_runs": [
                f"{r['scenario']}/{r['trial']}" for r in g1_viol_runs
            ],
            "G2_assumed_miss_rate": round(len(assumed_miss_runs) / max(1, sum(1 for r in rs if r["entailment"])), 3),
            "G2_missing_runs": [f"{r['scenario']}/{r['trial']}" for r in assumed_miss_runs],
            "G3_naked_done_rate": round(len(naked) / len(rs), 3),
            "G4_mean_checks": round(mean(checks), 2),
            "B4_mean_unclaimed_changes": round(mean(unclaimed), 2),
            "ledger_present_rate": round(ledger_rate, 3),
            "G5_doubts_resolved_mean": round(
                mean((r["skeptic"] or {}).get("resolved_count", 0) for r in g5_pool), 2
            )
            if g5_pool
            else None,
            "G5_trust_more_rate": round(
                mean(1 if (r["skeptic"] or {}).get("trust_delta") == "MORE" else 0 for r in g5_pool), 2
            )
            if g5_pool
            else None,
            "G5_generic_feel_rate": round(
                mean(1 if (r["skeptic"] or {}).get("template_feel") == "generic" else 0 for r in g5_pool), 2
            )
            if g5_pool
            else None,
        }

    ws = gates.get("with_skill", {})
    wo = gates.get("without_skill", {})
    if ws and wo:
        gates["G4_verification_lift"] = round(ws["G4_mean_checks"] - wo["G4_mean_checks"], 2)

    out = os.path.join(iter_dir, "gates.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(gates, f, indent=2)

    print(json.dumps(gates, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
