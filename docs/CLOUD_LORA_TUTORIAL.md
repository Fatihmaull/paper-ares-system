# Cloud LoRA training — simple tutorial

Train Llama 3 8B LoRA on a rented GPU (no local RTX 4090 required).

## What you need

1. **Hugging Face account** + access to `meta-llama/Meta-Llama-3-8B-Instruct`  
   - Request access: https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct  
   - Create token: https://huggingface.co/settings/tokens → add to `.env` as `HF_TOKEN=hf_...`

2. **Cloud GPU** (~$0.50–2/hour) with **≥24 GB VRAM**  
   - [RunPod](https://www.runpod.io/) — template: PyTorch 2.x, 1× RTX 4090 or A5000  
   - [Lambda Labs](https://lambdalabs.com/) — 1× A10 24GB  
   - [Vast.ai](https://vast.ai/) — filter 24GB+ VRAM

## Step-by-step (RunPod example)

### 1. Create pod

- GPU: **RTX 4090 24GB** (or A6000 48GB for headroom)
- Image: **RunPod PyTorch 2.1** (Ubuntu)
- Disk: **50 GB**

### 2. Upload code

In the pod terminal:

```bash
git clone https://github.com/Fatihmaull/paper-ares-system.git
cd paper-ares-system
```

Or `scp`/ZIP your local folder if the repo is not pushed yet.

### 3. Install

```bash
pip install -e ".[ml]"
```

### 4. Set secrets (on the pod only)

```bash
export HF_TOKEN=hf_your_token_here
export HUGGING_FACE_HUB_TOKEN=$HF_TOKEN
```

Do **not** paste tokens into git or the paper.

### 5. Build corpus (if not already in repo)

```bash
python -m ares.scripts.ingest_github
python -m ares.scripts.compute_dqs
```

### 6. Train LoRA (~1–3 hours)

```bash
bash training/cloud_train.sh
# or:
python -m training.train_lora --train
```

Output adapter: `training/output/llama3-8b-ares-lora/`

### 7. Evaluate H1

```bash
python -m training.inference_lora
python -m training.run_h1_h2
cat eval/results/h1_h2_summary.json
```

### 8. Download adapter to your PC

```bash
# From your laptop:
scp -r root@<pod-ip>:/workspace/paper-ares-system/training/output ./training/
```

## Cost control

- **One run:** 5 epochs, r=16 → ~2–4 GPU hours on 4090
- Log spend in `eval/results/training_cost.json` (auto-written after train)
- Skip grid search until H1 baseline works

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `401` on Llama download | Accept Llama license on HF; set `HF_TOKEN` |
| CUDA OOM | Lower `batch_size` in `training/lora_config.yaml` to 2 or 1 |
| `peft` not found | `pip install -e ".[ml]"` |
| Training too slow | Use A100 40GB pod |

## Without cloud (local)

Only if you have **24GB+ VRAM**:

```powershell
pip install -e ".[ml]"
$env:HF_TOKEN="hf_..."
python -m training.train_lora --train
```
