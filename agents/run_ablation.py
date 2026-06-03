"""H3 ablation with real benchmark snippets + Kuramoto r logging."""

from __future__ import annotations

import json
from pathlib import Path

from agents.orchestrator import Orchestrator, OrchestratorConfig

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results" / "ablation_h3.json"
KURAMOTO_LOG = ROOT / "eval" / "results" / "kuramoto_r.jsonl"
H3_BENCH = ROOT / "dataset" / "corpus" / "h3_benchmark.jsonl"


def load_h3_cases() -> list[tuple[str, str]]:
    cases = []
    if H3_BENCH.exists():
        for line in H3_BENCH.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                path = ROOT / rec["vulnerable_path"]
                if path.exists():
                    cases.append((rec["id"], path.read_text(encoding="utf-8")))
    if not cases:
        fallback = ROOT / "dataset" / "corpus" / "h3_snippets" / "h3-001.rs"
        cases = [("synthetic", fallback.read_text(encoding="utf-8"))]
    return cases


def count_chain_phases(findings) -> int:
    return len({f.chain_phase for f in findings})


def run_ablations() -> dict:
    configs = {
        "round_robin": OrchestratorConfig(use_kuramoto=False, use_memory=False, use_mendelian=False),
        "memory_only": OrchestratorConfig(use_kuramoto=False, use_memory=True, use_mendelian=False),
        "kuramoto_memory": OrchestratorConfig(use_kuramoto=True, use_memory=True, use_mendelian=False),
        "full": OrchestratorConfig(use_kuramoto=True, use_memory=True, use_mendelian=True),
    }
    cases = load_h3_cases()
    all_results = {}

    KURAMOTO_LOG.parent.mkdir(parents=True, exist_ok=True)
    with KURAMOTO_LOG.open("w", encoding="utf-8") as klog:
        for case_id, source in cases:
            case_results = {}
            for name, cfg in configs.items():
                orch = Orchestrator(config=cfg)
                findings = orch.run(source, f"h3_{case_id}")
                r = orch.scheduler.order_parameter() if cfg.use_kuramoto else None
                if r is not None:
                    klog.write(
                        json.dumps({"case": case_id, "config": name, "r": r, "tick": orch.tick})
                        + "\n"
                    )
                case_results[name] = {
                    "n_findings": len(findings),
                    "chain_phases": count_chain_phases(findings),
                    "classes": [f.class_id for f in findings],
                    "order_parameter_r": r,
                }
            all_results[case_id] = case_results

    rr = all_results[cases[0][0]]["round_robin"]["chain_phases"]
    best = max(
        all_results[cases[0][0]].values(), key=lambda x: x["chain_phases"]
    )["chain_phases"]
    h3_met = best >= 2 and rr < best

    summary = {"cases": all_results, "H3_target_met": h3_met}
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print(json.dumps(run_ablations(), indent=2))


if __name__ == "__main__":
    main()
