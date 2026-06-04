"""Mendelian fitness-weighted finding composition."""

from __future__ import annotations

from dataclasses import dataclass

from agents.domains import Finding


@dataclass
class ParentAgent:
    agent_id: str
    fitness: float
    findings: list[Finding]


def mendelian_merge(parents: list[ParentAgent], threshold: float = 0.3) -> list[Finding]:
    """Merge findings weighted by parent fitness (Eq. proposal mendelian)."""
    total_fitness = sum(p.fitness for p in parents) or 1.0
    merged: dict[tuple[str, int], tuple[float, Finding]] = {}

    for parent in parents:
        w = parent.fitness / total_fitness
        for f in parent.findings:
            key = (f.class_id, f.chain_phase)
            score = w * f.severity
            if key not in merged or score > merged[key][0]:
                merged[key] = (score, f)

    return [f for score, f in merged.values() if score >= threshold]
