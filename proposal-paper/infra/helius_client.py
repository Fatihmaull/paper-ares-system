"""Helius RPC client with credit logging."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
CREDIT_LOG = ROOT / "infra" / "results" / "helius_credits.jsonl"

# Per Helius docs: getTransactionsForAddress — 10 credits per 100 full transactions
CREDITS_PER_100_TX = 10


@dataclass
class CreditLedger:
    entries: list[dict] = field(default_factory=list)
    total_credits: float = 0.0

    def log(self, method: str, tx_count: int, credits: float) -> None:
        entry = {
            "timestamp": time.time(),
            "method": method,
            "tx_count": tx_count,
            "credits": credits,
        }
        self.entries.append(entry)
        self.total_credits += credits
        CREDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with CREDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def save_summary(self, path: Path | None = None) -> dict:
        path = path or ROOT / "infra" / "results" / "credit_summary.json"
        summary = {
            "total_credits": round(self.total_credits, 2),
            "n_calls": len(self.entries),
            "credits_per_day_estimate": round(self.total_credits, 2),
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary


class HeliusClient:
    def __init__(self, api_key: str | None = None, dry_run: bool = False):
        self.api_key = api_key or os.environ.get("HELIUS_API_KEY", "")
        self.dry_run = dry_run or not self.api_key
        self.base_url = "https://api.helius.xyz/v0"
        self.ledger = CreditLedger()

    def get_transactions_for_address(
        self, address: str, limit: int = 100
    ) -> list[dict]:
        credits = (limit / 100.0) * CREDITS_PER_100_TX
        if self.dry_run:
            mock_txs = [{"signature": f"mock_{i}", "slot": 1000 + i} for i in range(min(limit, 10))]
            self.ledger.log("getTransactionsForAddress", len(mock_txs), credits)
            return mock_txs

        if requests is None:
            raise RuntimeError("requests required for live Helius calls")

        url = f"{self.base_url}/addresses/{address}/transactions"
        params = {"api-key": self.api_key, "limit": limit}
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        txs = data if isinstance(data, list) else data.get("transactions", [])
        self.ledger.log("getTransactionsForAddress", len(txs), credits)
        return txs
