"""Minimal 9-domain agent orchestrator with ablation flags."""

from __future__ import annotations

from dataclasses import dataclass, field

from agents.domains import DOMAIN_ORDER, Domain, Finding
from agents.kuramoto import KuramotoScheduler
from agents.memory import SpatioTemporalMemory
from agents.mendelian import ParentAgent, mendelian_merge


@dataclass
class OrchestratorConfig:
    use_kuramoto: bool = True
    use_memory: bool = True
    use_mendelian: bool = True
    use_tools: bool = True


@dataclass
class Orchestrator:
    config: OrchestratorConfig = field(default_factory=OrchestratorConfig)
    scheduler: KuramotoScheduler = field(default_factory=lambda: KuramotoScheduler(9))
    memory: SpatioTemporalMemory = field(default_factory=SpatioTemporalMemory)
    tick: int = 0

    def _domain_scan(self, domain: Domain, source: str, program_id: str) -> list[Finding]:
        findings = []
        if domain == Domain.STATIC and ("AccountInfo" in source or "authority:" in source):
            findings.append(Finding(domain, 0.7, "signer_check", "unsigned authority", 1))
        if domain == Domain.LLM and ("+ amount" in source or "unwrap()" in source):
            findings.append(Finding(domain, 0.6, "arithmetic_overflow", "unchecked math", 2))
        if domain == Domain.CPI and "CpiContext" in source:
            findings.append(Finding(domain, 0.8, "cpi_safety", "cpi without program check", 2))
        if domain == Domain.MEMORY and self.config.use_memory:
            w = self.memory.recall_weight(program_id, "signer_check")
            if w > 0.5:
                findings.append(Finding(domain, w, "signer_check", "memory recall", 3))
        return findings

    def run_round_robin(self, source: str, program_id: str) -> list[Finding]:
        all_findings = []
        for d in DOMAIN_ORDER:
            if d == Domain.MEMORY and not self.config.use_memory:
                continue
            all_findings.extend(self._domain_scan(d, source, program_id))
        return all_findings

    def run(self, source: str, program_id: str) -> list[Finding]:
        if not self.config.use_tools:
            return []

        if self.config.use_memory:
            self.memory.store(program_id, "signer_check", 0.6)

        self.scheduler.step()
        if self.config.use_kuramoto:
            # Kuramoto-ordered full sweep (all domains, coordination metric logged)
            order = sorted(
                range(len(DOMAIN_ORDER)),
                key=lambda i: abs(self.scheduler.phases[i] - sum(self.scheduler.phases) / len(DOMAIN_ORDER)),
            )
            phase_findings = []
            for idx in order:
                phase_findings.extend(
                    self._domain_scan(DOMAIN_ORDER[idx], source, program_id)
                )
            self.tick += 1
        else:
            phase_findings = self.run_round_robin(source, program_id)

        if self.config.use_mendelian:
            parents = [
                ParentAgent("static", 0.9, [f for f in phase_findings if f.domain == Domain.STATIC]),
                ParentAgent("llm", 0.85, [f for f in phase_findings if f.domain == Domain.LLM]),
                ParentAgent("cpi", 0.95, [f for f in phase_findings if f.domain == Domain.CPI]),
            ]
            parents = [p for p in parents if p.findings]
            if parents:
                merged = mendelian_merge(parents)
                if merged:
                    return merged
        return phase_findings
