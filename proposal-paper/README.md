# ARES — Automated Resilience Evaluation System

> **Lokasi:** folder `proposal-paper/` di monorepo ARES. Jalankan perintah di bawah dari direktori ini (`cd proposal-paper`).

Research implementation for Solana **Rust-Anchor** smart contract security auditing: dataset, evaluation harness, LoRA training, multi-agent orchestration, and Helius telemetry.

Companion paper: [`main.tex`](main.tex) (IEEE-style **research proposal**; empirical tables in [`sections/empirical_results.tex`](sections/empirical_results.tex)).

**Public artifact:** https://github.com/Fatihmaull/paper-ares-system (tag `v0.1.0-pipeline` — see [docs/GITHUB_RELEASE.md](docs/GITHUB_RELEASE.md))

**Setup:** copy `.env.example` → `.env` (Helius + [OpenRouter](docs/OPENROUTER_SETUP.md) for few-shot; [cloud LoRA](docs/CLOUD_LORA_TUTORIAL.md) needs `HF_TOKEN`)

## Repository layout

```
ares/                 # Core package (dataset schema, DQS, corpus builder)
dataset/              # Taxonomy and corpus metadata
eval/                 # Splits, metrics, evaluation harness
training/             # LoRA config and training/baseline scripts
agents/               # Orchestrator, Kuramoto, memory, Mendelian composition
infra/                # Helius RPC client and validation scenarios
docs/                 # Labeling guide and architecture notes
```

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -e .
pip install -e ".[ml]"   # optional: LoRA training

# Build corpus v0.1 (≥200 template-seeded pairs for pipeline validation)
python -m ares.scripts.build_corpus

# Compute DQS and train/val/test splits
python -m ares.scripts.compute_dqs
python -m ares.scripts.run_eval --dry-run

# Agent ablation (synthetic H3 benchmark)
python -m agents.run_ablation

# Helius scenario dry-run (no API key required)
python -m infra.scenarios --dry-run
```

## Corpus status

| Version | Pairs | Notes |
|---------|-------|-------|
| v0.1 | ≥200 | Template-seeded pairs from public Anchor vulnerability patterns; replace with dual-reviewed real commits for publication |

See [`docs/LABELING_GUIDE.md`](docs/LABELING_GUIDE.md) for curation workflow.

## Hypotheses (evaluation targets)

- **H1:** LoRA F1 ≥ few-shot baseline + 20 pp on held-out test set
- **H2:** Precision > 85%, FPR < 20% on logic-heavy classes
- **H3:** Mendelian composition detects multi-phase chains single agents miss

## License

MIT — see [LICENSE](LICENSE).
