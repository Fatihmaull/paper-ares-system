"""Program-level train/val/test splits (70/15/15)."""

from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "dataset" / "corpus" / "manifest.jsonl"
SPLITS_OUT = ROOT / "dataset" / "corpus" / "splits.json"

TRAIN_RATIO, VAL_RATIO, TEST_RATIO = 0.70, 0.15, 0.15


def load_manifest() -> list[dict]:
    records = []
    with MANIFEST.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def program_level_split(records: list[dict], seed: int = 42) -> dict[str, list[str]]:
    """Group by program_id to prevent leakage across splits."""
    programs: dict[str, list[str]] = {}
    for r in records:
        programs.setdefault(r["program_id"], []).append(r["id"])

    prog_ids = sorted(programs.keys())
    rng = random.Random(seed)
    rng.shuffle(prog_ids)

    n = len(prog_ids)
    n_train = max(1, int(n * TRAIN_RATIO))
    n_val = max(1, int(n * VAL_RATIO))
    train_progs = prog_ids[:n_train]
    val_progs = prog_ids[n_train : n_train + n_val]
    test_progs = prog_ids[n_train + n_val :]

    def expand(prog_list: list[str]) -> list[str]:
        ids = []
        for p in prog_list:
            ids.extend(programs[p])
        return sorted(ids)

    return {
        "train": expand(train_progs),
        "val": expand(val_progs),
        "test": expand(test_progs),
        "train_programs": train_progs,
        "val_programs": val_progs,
        "test_programs": test_progs,
    }


def save_splits(splits: dict) -> Path:
    SPLITS_OUT.parent.mkdir(parents=True, exist_ok=True)
    SPLITS_OUT.write_text(json.dumps(splits, indent=2), encoding="utf-8")
    return SPLITS_OUT
