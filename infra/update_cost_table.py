"""Write measured Helius credits for paper table generation."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "infra" / "results" / "credit_summary.json"
OUT = ROOT / "eval" / "results" / "helius_measured.json"


def main() -> None:
    if SUMMARY.exists():
        data = json.loads(SUMMARY.read_text(encoding="utf-8"))
    else:
        data = {"total_credits": 0, "n_calls": 0, "note": "run infra.scenarios first"}
    data["illustrative_daily_budget"] = 25000
    data["measured_vs_illustrative_ratio"] = round(
        data.get("total_credits", 0) / 25000, 4
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
