"""VRust baseline — CLI when installed, else VRust-style MIR rules proxy."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from eval.confusion import confusion_for_class, save_confusion
from eval.metrics import compute_metrics
from eval.splits import load_manifest, program_level_split

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results" / "vrust_baseline.json"

VRUST_RULES = [
    ("signer_check", ["AccountInfo<'info>", "UncheckedAccount"]),
    ("cpi_safety", ["invoke(", "invoke_signed(", "CpiContext"]),
    ("arithmetic_overflow", ["+ amount", "- amount", "* amount", "unwrap()"]),
    ("account_validation", ["TokenAccount", "owner"]),
]


def vrust_rules_predict(source: str, expected_class: str) -> bool:
    for cls, markers in VRUST_RULES:
        if cls == expected_class and any(m in source for m in markers):
            return True
    return False


def vrust_cli_available() -> bool:
    return shutil.which("vrust") is not None


def vrust_cli_predict(source_path: Path, expected_class: str) -> bool | None:
    if not vrust_cli_available():
        return None
    try:
        proc = subprocess.run(
            ["vrust", "check", str(source_path)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        out = (proc.stdout + proc.stderr).lower()
        keywords = {
            "signer_check": ["signer", "authority"],
            "cpi_safety": ["cpi", "cross-program", "invoke"],
            "arithmetic_overflow": ["overflow", "arithmetic"],
            "account_validation": ["account", "owner", "validation"],
        }
        for kw in keywords.get(expected_class, []):
            if kw in out:
                return True
        return False
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return None


def run_vrust() -> dict:
    records = load_manifest()
    splits = program_level_split(records)
    ids = set(splits["test"])
    y_true, y_pred = [], []
    y_true_cls, y_pred_cls = [], []
    used_cli = vrust_cli_available()

    for r in records:
        if r["id"] not in ids:
            continue
        src_path = Path(r["vulnerable_path"])
        src = src_path.read_text(encoding="utf-8")
        pred = vrust_cli_predict(src_path, r["class"]) if used_cli else None
        if pred is None:
            pred = vrust_rules_predict(src, r["class"])
        y_true.append(True)
        y_pred.append(pred)
        y_true_cls.append(r["class"])
        y_pred_cls.append(r["class"] if pred else "none")

    m = compute_metrics(y_true, y_pred)
    confusions = {
        cls: confusion_for_class(y_true_cls, y_pred_cls, cls)
        for cls in ("account_validation", "signer_check", "cpi_safety", "arithmetic_overflow")
    }
    result = {
        "method": "vrust_cli" if used_cli else "vrust_rules_proxy",
        "vrust_installed": used_cli,
        "test": {
            "precision": round(m.precision, 4),
            "recall": round(m.recall, 4),
            "f1": round(m.f1, 4),
            "fpr": round(m.fpr, 4),
        },
    }
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(result, indent=2), encoding="utf-8")
    save_confusion(confusions, RESULTS.parent / "confusion_vrust.json")
    return result


def main() -> None:
    print(json.dumps(run_vrust(), indent=2))


if __name__ == "__main__":
    main()
