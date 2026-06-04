#!/usr/bin/env bash
# Cloud GPU LoRA training (RunPod / Lambda / similar)
# Usage: bash training/cloud_train.sh
set -euo pipefail
pip install -e ".[ml]"
export HF_HOME="${HF_HOME:-./training/output/hf_cache}"
python -m training.train_lora --train
echo "Adapter saved under training/output/llama3-8b-ares-lora/"
