"""Kuramoto synchronization scheduler (Eq. proposal kuramoto)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class KuramotoScheduler:
    n_agents: int
    coupling: float = 1.5
    natural_frequencies: list[float] = field(default_factory=list)
    phases: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.natural_frequencies:
            self.natural_frequencies = [1.0 + 0.1 * i for i in range(self.n_agents)]
        if not self.phases:
            self.phases = [2 * math.pi * i / self.n_agents for i in range(self.n_agents)]

    def order_parameter(self) -> float:
        """Collective synchronization strength r in [0, 1]."""
        n = self.n_agents
        if n == 0:
            return 0.0
        sum_cos = sum(math.cos(p) for p in self.phases)
        sum_sin = sum(math.sin(p) for p in self.phases)
        return math.sqrt(sum_cos**2 + sum_sin**2) / n

    def step(self, dt: float = 0.1) -> float:
        new_phases = []
        for i, theta_i in enumerate(self.phases):
            d_theta = self.natural_frequencies[i]
            for j, theta_j in enumerate(self.phases):
                if i != j:
                    d_theta += (self.coupling / self.n_agents) * math.sin(theta_j - theta_i)
            new_phases.append(theta_i + d_theta * dt)
        self.phases = new_phases
        return self.order_parameter()

    def next_domain_index(self, tick: int) -> int:
        """Select agent with phase closest to mean — coordinated scheduling."""
        mean_phase = sum(self.phases) / len(self.phases)
        deltas = [abs(p - mean_phase) for p in self.phases]
        return deltas.index(min(deltas)) % self.n_agents
