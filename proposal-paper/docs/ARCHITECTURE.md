# ARES Architecture

## Data flow

```
Corpus (vulnerable/patched pairs)
        │
        ▼
   DQS + splits (70/15/15, program-level)
        │
   ┌────┴────┐
   ▼         ▼
Few-shot   LoRA fine-tune (Llama 3 8B)
baseline       │
   └────┬──────┘
        ▼
  Agent orchestrator
  ├── Kuramoto scheduler
  ├── Spatio-temporal memory
  ├── Mendelian composition
  └── Tool domains (static, LLM, RPC, …)
        │
        ▼
  Helius telemetry (scenarios A/B/C)
```

## Agent domains (9)

| Domain | Role |
|--------|------|
| static | Anchor/Rust static patterns |
| llm | Fine-tuned vulnerability classifier |
| rpc | Solana RPC / Helius history |
| web | Off-chain gateway analysis |
| fuzz | Fuzzing orchestration hook |
| cpi | CPI graph analysis |
| triage | Finding ranking |
| compliance | OWASP / SFC mapping |
| memory | Cross-contract context |

## Ablation matrix

| Config | Kuramoto | Memory | Mendelian |
|--------|----------|--------|-----------|
| baseline | off | off | off |
| +memory | off | on | off |
| +kuramoto | on | on | off |
| full | on | on | on |
