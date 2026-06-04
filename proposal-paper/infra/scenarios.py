"""Helius validation scenarios A–C with measured credit logging."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from infra.helius_client import HeliusClient

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "infra" / "results" / "scenarios.json"

# Anonymized program IDs for write-ups
SCENARIO_PROGRAMS = [
    "ProgAnonA1111111111111111111111111111111111",
    "ProgAnonB2222222222222222222222222222222222",
]


def scenario_a(client: HeliusClient) -> dict:
    """Parallel history fetch + temporal sorting for chain reconstruction."""
    all_txs = []
    for addr in SCENARIO_PROGRAMS[:1]:
        txs = client.get_transactions_for_address(addr, limit=100)
        all_txs.extend(txs)
    sorted_txs = sorted(all_txs, key=lambda t: t.get("slot", 0))
    return {"scenario": "A", "tx_count": len(sorted_txs), "sorted": True}


def scenario_b(client: HeliusClient) -> dict:
    """Gateway monitoring — poll recent activity."""
    addr = SCENARIO_PROGRAMS[0]
    txs = client.get_transactions_for_address(addr, limit=50)
    return {"scenario": "B", "gateway_poll": True, "tx_count": len(txs)}


def scenario_c(client: HeliusClient) -> dict:
    """Cron over program list."""
    total = 0
    for addr in SCENARIO_PROGRAMS:
        txs = client.get_transactions_for_address(addr, limit=25)
        total += len(txs)
    return {"scenario": "C", "programs_polled": len(SCENARIO_PROGRAMS), "tx_count": total}


def run_all(dry_run: bool = True) -> dict:
    client = HeliusClient(dry_run=dry_run)
    results = {
        "A": scenario_a(client),
        "B": scenario_b(client),
        "C": scenario_c(client),
        "credit_summary": client.ledger.save_summary(),
    }
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def main() -> None:
    from ares.env_loader import load_env

    load_env()
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--live", action="store_true", help="Use HELIUS_API_KEY")
    args = parser.parse_args()
    dry = not args.live
    print(json.dumps(run_all(dry_run=dry), indent=2))


if __name__ == "__main__":
    main()
