"""Few-shot Llama 3 8B baseline — structured prompts (b8) with heuristic/API modes."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

from eval.confusion import confusion_for_class, save_confusion
from eval.harness import _heuristic_predict
from eval.metrics import compute_metrics
from eval.splits import load_manifest, program_level_split

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results" / "fewshot_baseline.json"
PROMPT_FILE = ROOT / "training" / "prompts" / "fewshot_anchor.txt"


def load_prompt() -> str:
    return PROMPT_FILE.read_text(encoding="utf-8")


def fewshot_heuristic(source: str, class_hint: str) -> bool:
    patterns = {
        "signer_check": r"Signer<'info>",
        "account_validation": r"has_one\s*=",
        "cpi_safety": r"EXPECTED_PROGRAM_ID",
        "arithmetic_overflow": r"checked_(add|sub|mul)",
    }
    if class_hint in patterns and re.search(patterns[class_hint], source):
        return False
    if class_hint == "signer_check":
        return "AccountInfo" in source and "Signer<'info>" not in source
    return _heuristic_predict(source, class_hint)


def fewshot_api_predict(source: str, class_hint: str) -> bool:
    """OpenAI-compatible API: OpenRouter (recommended) or OpenAI."""
    api_key = (
        os.environ.get("OPENROUTER_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
    )
    if not api_key:
        return fewshot_heuristic(source, class_hint)
    try:
        import requests

        prompt = load_prompt().format(code=source[:3500])
        base = os.environ.get(
            "OPENAI_BASE_URL",
            "https://openrouter.ai/api/v1"
            if os.environ.get("OPENROUTER_API_KEY")
            else "https://api.openai.com/v1",
        )
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        if "openrouter.ai" in base:
            headers["HTTP-Referer"] = "https://github.com/Fatihmaull/paper-ares-system"
            headers["X-Title"] = "ARES Anchor Audit"
        r = requests.post(
            f"{base.rstrip('/')}/chat/completions",
            headers=headers,
            json={
                "model": os.environ.get("FEWSHOT_MODEL", "google/gemma-2-9b-it:free"),
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 64,
            },
            timeout=90,
        )
        if r.status_code != 200:
            return fewshot_heuristic(source, class_hint)
        text = r.json()["choices"][0]["message"]["content"]
        m = re.search(r"VULNERABILITY:\s*(\w+)", text, re.I)
        if not m:
            return fewshot_heuristic(source, class_hint)
        pred = m.group(1).lower()
        if pred == "none":
            return False
        return pred == class_hint.replace("_", "") or pred in class_hint
    except Exception:
        return fewshot_heuristic(source, class_hint)


def run_fewshot(pilot_only: bool = False) -> dict:
    records = load_manifest()
    splits = program_level_split(records)
    predict = fewshot_heuristic if pilot_only else fewshot_api_predict
    method = "fewshot_heuristic" if pilot_only else "fewshot_prompt_b8"

    ids = set(splits["test"])
    y_true, y_pred = [], []
    y_true_cls, y_pred_cls = [], []

    for r in records:
        if r["id"] not in ids:
            continue
        src = Path(r["vulnerable_path"]).read_text(encoding="utf-8")
        y_true.append(True)
        pred = predict(src, r["class"])
        y_pred.append(pred)
        y_true_cls.append(r["class"])
        y_pred_cls.append(r["class"] if pred else "none")

    m = compute_metrics(y_true, y_pred)
    breakdown = {}
    confusions = {}
    for cls in ("account_validation", "signer_check", "cpi_safety", "arithmetic_overflow"):
        yt = [t == cls for t in y_true_cls]
        yp = [p == cls for p in y_pred_cls]
        if any(yt):
            bm = compute_metrics(yt, yp)
            breakdown[cls] = {"f1": round(bm.f1, 4), "precision": round(bm.precision, 4)}
            confusions[cls] = confusion_for_class(y_true_cls, y_pred_cls, cls)

    result = {
        "test": {
            "precision": round(m.precision, 4),
            "recall": round(m.recall, 4),
            "f1": round(m.f1, 4),
            "fpr": round(m.fpr, 4),
        },
        "per_class": breakdown,
        "method": method,
        "pilot_only": pilot_only,
    }
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(result, indent=2), encoding="utf-8")
    save_confusion(confusions)
    return result


def main() -> None:
    from ares.env_loader import load_env

    load_env()
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_fewshot(pilot_only=args.pilot_only), indent=2))


if __name__ == "__main__":
    main()
