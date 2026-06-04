"""Compare few-shot vs LoRA for H1/H2 and write summary."""

from __future__ import annotations

import json
from pathlib import Path

from training.baseline_fewshot import run_fewshot
from training.inference_lora import run_inference

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "eval" / "results" / "h1_h2_summary.json"


def main() -> None:
    few = run_fewshot(pilot_only=False)
    lora = run_inference()
    f1_few = few["test"]["f1"]
    f1_lora = lora["test"]["f1"]
    delta_pp = (f1_lora - f1_few) * 100

    summary = {
        "H1_target_met": delta_pp >= 20.0,
        "f1_fewshot": f1_few,
        "f1_lora": f1_lora,
        "f1_delta_pp": round(delta_pp, 2),
        "H2_precision": lora["test"]["precision"],
        "H2_fpr": lora["test"]["fpr"],
        "H2_target_met": lora["test"]["precision"] > 0.85 and lora["test"]["fpr"] < 0.20,
        "fewshot": few,
        "lora": lora,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
