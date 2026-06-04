#!/usr/bin/env python3
"""Run full ARES pipeline end-to-end (Phase 2)."""

import subprocess
import sys

STEPS = [
    ["python", "-m", "ares.scripts.ingest_github"],
    ["python", "-m", "ares.scripts.compute_dqs"],
    ["python", "-m", "ares.scripts.run_eval", "--dry-run"],
    ["python", "-m", "training.baseline_fewshot"],
    ["python", "-m", "training.baseline_vrust"],
    ["python", "-m", "training.inference_lora"],
    ["python", "-m", "training.run_h1_h2"],
    ["python", "-m", "agents.run_ablation"],
    ["python", "-m", "infra.scenarios", "--dry-run"],
    ["python", "-m", "infra.update_cost_table"],
    ["python", "-m", "ares.scripts.generate_paper_stats"],
]


def main() -> int:
    from ares.env_loader import load_env

    load_env()
    for cmd in STEPS:
        print(">>", " ".join(cmd))
        subprocess.run(cmd, check=True)
    print("Pipeline complete. Proposal PDF: .\\compile.ps1 (or ..\\compile.ps1 from repo root)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
