"""Classification metrics for vulnerability detection."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Metrics:
    precision: float
    recall: float
    f1: float
    fpr: float
    tp: int
    fp: int
    tn: int
    fn: int


def compute_metrics(y_true: list[bool], y_pred: list[bool]) -> Metrics:
    tp = fp = tn = fn = 0
    for t, p in zip(y_true, y_pred):
        if t and p:
            tp += 1
        elif not t and p:
            fp += 1
        elif t and not p:
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return Metrics(precision, recall, f1, fpr, tp, fp, tn, fn)
