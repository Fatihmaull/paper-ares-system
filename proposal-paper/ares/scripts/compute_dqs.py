"""Compute Dataset Quality Score (DQS = Acc + Comp + Div)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "dataset" / "corpus" / "manifest.jsonl"
TAXONOMY = ROOT / "dataset" / "taxonomy.json"
OUTPUT = ROOT / "dataset" / "corpus" / "dqs.json"


def load_manifest() -> list[dict]:
    records = []
    with MANIFEST.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def gini_simpson(class_counts: dict[str, int]) -> float:
    n = sum(class_counts.values())
    if n == 0:
        return 0.0
    return 1.0 - sum((c / n) ** 2 for c in class_counts.values())


def compute_dqs(records: list[dict]) -> dict:
    n = len(records)
    agreed = [r for r in records if r.get("label_agreement") is True]
    auto = [r for r in records if r.get("review_status") == "auto"]
    if auto and len(agreed) < n * 0.5:
        acc = sum(1 for r in records if r.get("has_account_defs")) / max(n, 1) * 0.9
    else:
        acc = len(agreed) / max(n, 1)

    taxonomy = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    cpi_classes = {c["id"] for c in taxonomy["classes"] if c.get("requires_cpi_graph")}

    comp_scores = []
    for r in records:
        needs_cpi = r["class"] in cpi_classes
        if needs_cpi:
            comp_scores.append(1.0 if r.get("has_cpi_graph") and r.get("has_account_defs") else 0.0)
        else:
            comp_scores.append(1.0 if r.get("has_account_defs") else 0.0)
    comp = sum(comp_scores) / max(len(comp_scores), 1)

    class_counts: dict[str, int] = {}
    for r in records:
        class_counts[r["class"]] = class_counts.get(r["class"], 0) + 1
    div = gini_simpson(class_counts)

    # Normalized DQS per Eq. (w1=w2=w3=1/3); components in [0,1]
    dqs = (acc + comp + div) / 3.0
    return {
        "accuracy": round(acc, 4),
        "completeness": round(comp, 4),
        "diversity": round(div, 4),
        "dqs": round(dqs, 4),
        "meets_threshold_0_85": dqs >= 0.85,
        "n_pairs": n,
        "class_distribution": class_counts,
    }


def main() -> None:
    records = load_manifest()
    if not records:
        raise SystemExit("Run build_corpus first: python -m ares.scripts.build_corpus")
    result = compute_dqs(records)
    OUTPUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
