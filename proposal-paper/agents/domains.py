"""Nine logical agent domains."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Domain(str, Enum):
    STATIC = "static"
    LLM = "llm"
    RPC = "rpc"
    WEB = "web"
    FUZZ = "fuzz"
    CPI = "cpi"
    TRIAGE = "triage"
    COMPLIANCE = "compliance"
    MEMORY = "memory"


@dataclass
class Finding:
    domain: Domain
    severity: float
    class_id: str
    description: str
    chain_phase: int = 1


DOMAIN_ORDER = list(Domain)
