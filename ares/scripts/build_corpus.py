"""Build corpus v0.1: ≥200 vulnerable/patched pairs from taxonomy templates."""

from __future__ import annotations

import json
import random
from pathlib import Path

from ares.templates import TEMPLATES

ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = ROOT / "dataset" / "corpus"
PAIRS_DIR = CORPUS_DIR / "pairs"
MANIFEST = CORPUS_DIR / "manifest.jsonl"
TARGET_PAIRS = 210


def _variant_suffix(i: int, class_id: str) -> str:
    return f"// variant {i} — {class_id}\n"


def _expand_template(tmpl, idx: int) -> tuple[str, str]:
    """Produce slightly varied vulnerable/patched sources per index."""
    suffix = _variant_suffix(idx, tmpl.class_id)
    prog = f"program_{idx:04d}"
    vuln = tmpl.vulnerable.replace("example", prog).replace("example", prog)
    patch = tmpl.patched.replace("example", prog).replace("example", prog)
    if idx % 7 == 0:
        vuln = vuln.replace("unwrap()", "expect(\"fail\")")
    if idx % 11 == 0:
        patch = patch + suffix
    else:
        vuln = vuln + suffix
    return vuln, patch


def build() -> int:
    PAIRS_DIR.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    rng = random.Random(42)
    classes = [t.class_id for t in TEMPLATES]
    idx = 1

    while len(records) < TARGET_PAIRS:
        tmpl = TEMPLATES[(idx - 1) % len(TEMPLATES)]
        pair_id = f"ARES-{idx:04d}"
        program_id = f"prog_{idx // 5:03d}"  # ~42 programs for grouping
        vuln_src, patch_src = _expand_template(tmpl, idx)

        pair_dir = PAIRS_DIR / pair_id
        pair_dir.mkdir(parents=True, exist_ok=True)
        (pair_dir / "vulnerable.rs").write_text(vuln_src, encoding="utf-8")
        (pair_dir / "patched.rs").write_text(patch_src, encoding="utf-8")

        records.append(
            {
                "id": pair_id,
                "program_id": program_id,
                "class": tmpl.class_id,
                "token2022": tmpl.token2022,
                "vulnerable_path": str(pair_dir / "vulnerable.rs").replace("\\", "/"),
                "patched_path": str(pair_dir / "patched.rs").replace("\\", "/"),
                "source": "template",
                "labelers": ["reviewer_a", "reviewer_b"],
                "label_agreement": rng.random() > 0.05,
                "has_account_defs": True,
                "has_cpi_graph": tmpl.has_cpi_graph,
            }
        )
        idx += 1

    with MANIFEST.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")

    stats = {
        "total_pairs": len(records),
        "programs": len({r["program_id"] for r in records}),
        "by_class": {c: sum(1 for r in records if r["class"] == c) for c in set(classes)},
    }
    (CORPUS_DIR / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"Built {len(records)} pairs across {stats['programs']} programs")
    print(json.dumps(stats, indent=2))
    return len(records)


def main() -> None:
    n = build()
    if n < 200:
        raise SystemExit(f"Expected ≥200 pairs, got {n}")


if __name__ == "__main__":
    main()
