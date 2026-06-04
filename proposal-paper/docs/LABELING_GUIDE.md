# ARES Dataset Labeling Guide

## Vulnerability taxonomy

| Class ID | Name | Description |
|----------|------|-------------|
| `account_validation` | Account Validation | Missing or weak checks on account type, owner, or data matching |
| `signer_check` | Signer Checks | Authority not validated via `Signer` or `#[account(signer)]` |
| `cpi_safety` | CPI Safety | Unvalidated program ID or account relationships in CPI |
| `arithmetic_overflow` | Arithmetic Overflow | Unchecked math on token amounts or balances |
| `token2022` | Token-2022 extension | Token-2022-specific account extensions (tag only) |

## Pair structure

Each record in `dataset/corpus/manifest.jsonl`:

```json
{
  "id": "ARES-0001",
  "program_id": "example_program_01",
  "class": "signer_check",
  "token2022": false,
  "vulnerable_path": "dataset/corpus/pairs/ARES-0001/vulnerable.rs",
  "patched_path": "dataset/corpus/pairs/ARES-0001/patched.rs",
  "source": "template|audit_report|github_commit",
  "labelers": ["reviewer_a", "reviewer_b"],
  "label_agreement": true,
  "has_account_defs": true,
  "has_cpi_graph": false
}
```

## Dual-reviewer workflow

1. Reviewer A labels pair as valid/invalid and assigns class.
2. Reviewer B independently confirms.
3. `label_agreement` must be true for DQS accuracy component.
4. Disputes go to third reviewer; excluded until resolved.

## DQS components

- **Acc** — fraction of pairs with dual agreement
- **Comp** — fraction with account definitions and CPI graph when class requires CPI
- **Div** — Gini-Simpson diversity across classes (target ≥ 0.85 aggregate DQS)

## Replacing template-seeded data

v0.1 template pairs validate the pipeline only. For publication:

1. Curate from Neodyme audit reports, disclosed incidents, and fix commits.
2. Set `source` to `audit_report` or `github_commit`.
3. Re-run `python -m ares.scripts.compute_dqs`.
