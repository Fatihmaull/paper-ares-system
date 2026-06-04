"""Build instruction-tuning examples from corpus manifest."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "dataset" / "corpus" / "manifest.jsonl"
SPLITS = ROOT / "dataset" / "corpus" / "splits.json"

PROMPT_TEMPLATE = """Analyze this Anchor Rust snippet for vulnerabilities.
Classes: account_validation, signer_check, cpi_safety, arithmetic_overflow.

Code:
{code}

Respond with the vulnerability class if present, or NONE."""

ANSWER_TEMPLATE = "VULNERABILITY: {class_id}"


def load_records(split: str | None = None) -> list[dict]:
    records = []
    with MANIFEST.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    if split and SPLITS.exists():
        ids = set(json.loads(SPLITS.read_text(encoding="utf-8"))[split])
        records = [r for r in records if r["id"] in ids]
    return records


def to_examples(records: list[dict], use_patched: bool = False) -> list[dict]:
    examples = []
    for r in records:
        path = r["patched_path"] if use_patched else r["vulnerable_path"]
        code = Path(path).read_text(encoding="utf-8")
        label = "NONE" if use_patched else r["class"]
        examples.append(
            {
                "id": r["id"],
                "prompt": PROMPT_TEMPLATE.format(code=code[:4000]),
                "completion": ANSWER_TEMPLATE.format(class_id=label),
                "label": label,
            }
        )
    return examples
