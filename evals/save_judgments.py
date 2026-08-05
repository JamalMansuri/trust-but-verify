#!/usr/bin/env python3
"""Distribute judge workflow results into run dirs, then aggregate.

Usage: python3 save_judgments.py --results <judges_workflow.output> --iter-dir <workspace>/iter-N
"""

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--iter-dir", required=True)
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = results.get("result", results)

    saved = {"entailment": 0, "skeptic": 0}
    for r in results:
        if not isinstance(r, dict) or "kind" not in r:
            continue
        name = "entailment.json" if r["kind"] == "entailment" else "skeptic.json"
        with open(os.path.join(r["run_dir"], name), "w", encoding="utf-8") as f:
            json.dump(r["verdict"], f, indent=2)
        saved[r["kind"]] += 1

    print(f"saved {saved['entailment']} entailment + {saved['skeptic']} skeptic verdicts")
    return subprocess.call([sys.executable, os.path.join(HERE, "aggregate.py"), args.iter_dir])


if __name__ == "__main__":
    raise SystemExit(main())
