"""Evaluation harness: load splits, run predictors, aggregate metrics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from eval.metrics import Metrics, compute_metrics
from eval.splits import load_manifest, program_level_split, save_splits

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "eval" / "results"


def _heuristic_predict(source: str, class_id: str) -> bool:
    """Rule-based detector for pipeline validation (not production model)."""
    vuln_markers = {
        "signer_check": ["AccountInfo", "authority: AccountInfo"],
        "account_validation": ["constraint =", "has_one"],
        "cpi_safety": ["EXPECTED_PROGRAM_ID", "InvalidProgram"],
        "arithmetic_overflow": ["checked_add", "checked_sub", "ok_or"],
    }
    markers = vuln_markers.get(class_id, [])
    # Predict vulnerable if patch markers absent in source treated as "finding"
    has_fix = any(m in source for m in markers)
    return not has_fix  # vulnerable code lacks fix markers


def evaluate_split(
    records: list[dict],
    split_ids: set[str],
    predict_fn: Callable[[dict], bool],
) -> Metrics:
    y_true, y_pred = [], []
    for r in records:
        if r["id"] not in split_ids:
            continue
        vuln_src = Path(r["vulnerable_path"]).read_text(encoding="utf-8")
        y_true.append(True)  # all pairs are vulnerable-labeled
        y_pred.append(predict_fn({"source": vuln_src, "class": r["class"]}))
    return compute_metrics(y_true, y_pred)


def run_harness(predict_fn: Callable[[dict], bool] | None = None) -> dict:
    predict_fn = predict_fn or (
        lambda ctx: _heuristic_predict(ctx["source"], ctx["class"])
    )
    records = load_manifest()
    splits = program_level_split(records)
    save_splits(splits)

    results = {}
    for split_name in ("train", "val", "test"):
        m = evaluate_split(records, set(splits[split_name]), predict_fn)
        results[split_name] = {
            "precision": round(m.precision, 4),
            "recall": round(m.recall, 4),
            "f1": round(m.f1, 4),
            "fpr": round(m.fpr, 4),
            "tp": m.tp,
            "fp": m.fp,
            "tn": m.tn,
            "fn": m.fn,
        }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / "harness_baseline.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results
