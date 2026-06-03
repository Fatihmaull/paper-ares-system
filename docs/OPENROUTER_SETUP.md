# Few-shot baseline via OpenRouter (no OpenAI key)

OpenRouter exposes many models through one **OpenAI-compatible** API. Several models have a **free** tier (limits apply; check https://openrouter.ai/models).

## Setup

1. Create account: https://openrouter.ai/
2. Create API key: https://openrouter.ai/keys
3. Add to `.env` (copy from `.env.example`):

```env
OPENROUTER_API_KEY=sk-or-v1-...
OPENAI_BASE_URL=https://openrouter.ai/api/v1
FEWSHOT_MODEL=google/gemma-2-9b-it:free
```

4. Run:

```bash
python -m training.baseline_fewshot
```

## Free / cheap model examples

| Model ID | Notes |
|----------|--------|
| `google/gemma-2-9b-it:free` | Free tier, good for short classification |
| `meta-llama/llama-3.2-3b-instruct:free` | Free tier (if available on your account) |
| `qwen/qwen-2.5-7b-instruct` | Low cost |

Change `FEWSHOT_MODEL` in `.env` without code changes.

## Credits

- OpenRouter may give **starting credits** on signup
- Free models can rate-limit; for thesis runs, add ~$5 credits if needed

## Fallback

If API fails, the harness falls back to heuristics:

```bash
python -m training.baseline_fewshot --pilot-only
```
