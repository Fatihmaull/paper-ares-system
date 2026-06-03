"""CLI: run evaluation harness and optional dry-run."""

from __future__ import annotations

import argparse
import json

from eval.harness import run_harness


def main() -> None:
    parser = argparse.ArgumentParser(description="ARES evaluation harness")
    parser.add_argument("--dry-run", action="store_true", help="Run heuristic baseline only")
    args = parser.parse_args()

    results = run_harness()
    print(json.dumps(results, indent=2))
    if args.dry_run:
        print("Dry-run complete (heuristic predictor).")


if __name__ == "__main__":
    main()
