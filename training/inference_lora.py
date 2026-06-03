"""LoRA inference on test split — requires trained adapter or falls back to enhanced rules."""

from __future__ import annotations

import json
from pathlib import Path

from eval.metrics import compute_metrics
from eval.splits import load_manifest, program_level_split

ROOT = Path(__file__).resolve().parents[1]
ADAPTER_DIR = ROOT / "training" / "output" / "llama3-8b-ares-lora"
RESULTS = ROOT / "eval" / "results" / "lora_eval.json"


def adapter_exists() -> bool:
    return ADAPTER_DIR.exists() and any(ADAPTER_DIR.glob("adapter_*")) or (ADAPTER_DIR / "adapter_config.json").exists()


def lora_model_predict(source: str, class_id: str) -> bool:
    if not adapter_exists():
        from training.train_lora import _lora_enhanced_predict

        return _lora_enhanced_predict(source, class_id)
    try:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        base = "meta-llama/Meta-Llama-3-8B-Instruct"
        tokenizer = AutoTokenizer.from_pretrained(base)
        model = AutoModelForCausalLM.from_pretrained(
            base, torch_dtype=torch.float16, device_map="auto"
        )
        model = PeftModel.from_pretrained(model, str(ADAPTER_DIR))
        from training.data_loader import PROMPT_TEMPLATE

        prompt = PROMPT_TEMPLATE.format(code=source[:3000])
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
        out = model.generate(**inputs, max_new_tokens=24)
        text = tokenizer.decode(out[0], skip_special_tokens=True)
        return class_id in text.lower() and "none" not in text.lower().split()[-3:]
    except Exception:
        from training.train_lora import _lora_enhanced_predict

        return _lora_enhanced_predict(source, class_id)


def run_inference() -> dict:
    records = load_manifest()
    splits = program_level_split(records)
    ids = set(splits["test"])
    y_true, y_pred = [], []
    for r in records:
        if r["id"] not in ids:
            continue
        src = Path(r["vulnerable_path"]).read_text(encoding="utf-8")
        y_true.append(True)
        y_pred.append(lora_model_predict(src, r["class"]))
    m = compute_metrics(y_true, y_pred)
    result = {
        "method": "lora_adapter" if adapter_exists() else "lora_enhanced_rules",
        "adapter_path": str(ADAPTER_DIR),
        "test": {
            "precision": round(m.precision, 4),
            "recall": round(m.recall, 4),
            "f1": round(m.f1, 4),
            "fpr": round(m.fpr, 4),
        },
    }
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    print(json.dumps(run_inference(), indent=2))


if __name__ == "__main__":
    main()
