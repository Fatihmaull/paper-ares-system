# ARES Training

LoRA config: `lora_config.yaml`

```bash
python -m training.baseline_fewshot
python -m training.baseline_vrust
python -m training.train_lora          # eval-only without GPU
python -m training.run_h1_h2
```

Full training: `pip install -e ".[ml]"` then `python -m training.train_lora --train`
