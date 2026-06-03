# Reproducibility (v1.0.0)

## Tags

| Tag | Contents |
|-----|----------|
| `v0.1.0-pipeline` | Proposal + template/pilot pipeline |
| `v1.0.0` | Corpus v1.0 ingestion + empirical eval scripts |

## Full pipeline

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -e .
pip install -e ".[ml]"   # only for cloud LoRA

python -m ares.scripts.ingest_github
python -m ares.scripts.compute_dqs
python -m training.baseline_fewshot
python -m training.baseline_vrust
python -m training.inference_lora
python -m training.run_h1_h2
python -m agents.run_ablation
python -m infra.scenarios --dry-run
python -m infra.update_cost_table
python -m ares.scripts.generate_paper_stats
```

## Cloud LoRA

```bash
bash training/cloud_train.sh
python -m training.inference_lora
```

## Environment variables

| Variable | Purpose |
|----------|---------|
| `GITHUB_TOKEN` | Optional: live commit ingestion |
| `HELIUS_API_KEY` | Live Helius scenarios |
| `OPENROUTER_API_KEY` | Few-shot via [OpenRouter](docs/OPENROUTER_SETUP.md) (free models available) |
| `OPENAI_API_KEY` | Optional: OpenAI direct instead of OpenRouter |
| `HELIUS_API_KEY` | Live Helius scenarios (`python -m infra.scenarios --live`) |
| `HF_TOKEN` | HuggingFace — **required** for [cloud LoRA](docs/CLOUD_LORA_TUTORIAL.md) |
