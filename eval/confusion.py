"""Per-class confusion matrices for evaluation."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "eval" / "results"


def confusion_for_class(y_true: list[str], y_pred: list[str], positive: str) -> dict:
    tp = fp = tn = fn = 0
    for t, p in zip(y_true, y_pred):
        t_pos = t == positive
        p_pos = p == positive
        if t_pos and p_pos:
            tp += 1
        elif not t_pos and p_pos:
            fp += 1
        elif t_pos and not p_pos:
            fn += 1
        else:
            tn += 1
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "class": positive}


def save_confusion(per_class: dict, path: Path | None = None) -> Path:
    path = path or RESULTS_DIR / "confusion_matrix.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(per_class, indent=2), encoding="utf-8")
    return path
