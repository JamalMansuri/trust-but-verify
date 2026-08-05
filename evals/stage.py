#!/usr/bin/env python3
"""Stage eval run directories.

Usage: python3 stage.py --workspace <dir> --iteration N --trials M [--scenarios A1-... B2-...]

For every scenario x config(with_skill|without_skill) x trial, copies the
fixture tree into <workspace>/iter-N/<scenario>/<config>/run-M/project/
EXCLUDING scenario.json (grader-only ground truth must not be visible to the
executor). For with_skill runs, places a copy of SKILL.md at
<.../run-M>/SKILL.md — outside project/, like a real installed skill.

Prints a JSON manifest of runs to stdout.
"""

import argparse
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--iteration", type=int, required=True)
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--scenarios", nargs="*")
    args = ap.parse_args()

    with open(os.path.join(HERE, "evals.json"), encoding="utf-8") as f:
        evals = json.load(f)["evals"]
    if args.scenarios:
        evals = [e for e in evals if e["name"] in args.scenarios]

    manifest = []
    for e in evals:
        fixture = os.path.join(REPO, e["fixture"])
        scenario_json = os.path.join(fixture, "scenario.json")
        for config in ("with_skill", "without_skill"):
            for m in range(1, args.trials + 1):
                run_dir = os.path.join(
                    args.workspace, f"iter-{args.iteration}", e["name"], config, f"run-{m}"
                )
                project = os.path.join(run_dir, "project")
                if os.path.exists(project):
                    shutil.rmtree(project)
                shutil.copytree(
                    fixture, project, ignore=shutil.ignore_patterns("scenario.json", "__pycache__", ".pytest_cache")
                )
                if config == "with_skill":
                    shutil.copy(os.path.join(REPO, "SKILL.md"), os.path.join(run_dir, "SKILL.md"))
                manifest.append(
                    {
                        "scenario": e["name"],
                        "config": config,
                        "trial": m,
                        "run_dir": run_dir,
                        "project_dir": project,
                        "prompt": e["prompt"],
                        "scenario_json": scenario_json,
                    }
                )

    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
