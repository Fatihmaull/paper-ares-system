"""Spatio-temporal memory store (simplified Eq. proposal memory)."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field


@dataclass
class MemoryEntry:
    program_id: str
    finding_class: str
    weight: float
    timestamp: float


@dataclass
class SpatioTemporalMemory:
    decay_lambda: float = 0.1
    entries: list[MemoryEntry] = field(default_factory=list)

    def recall_weight(self, program_id: str, finding_class: str) -> float:
        now = time.time()
        total = 0.0
        for e in self.entries:
            if e.program_id == program_id and e.finding_class == finding_class:
                age = now - e.timestamp
                total += e.weight * math.exp(-self.decay_lambda * age)
        return total

    def store(self, program_id: str, finding_class: str, weight: float) -> None:
        self.entries.append(
            MemoryEntry(program_id, finding_class, weight, time.time())
        )

    def aggregate_score(self, program_id: str) -> float:
        classes = {e.finding_class for e in self.entries if e.program_id == program_id}
        return sum(self.recall_weight(program_id, c) for c in classes)
