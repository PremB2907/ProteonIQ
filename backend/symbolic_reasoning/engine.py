"""
ProteonIQ - Canonical ExpertSystemEngine
"""

from typing import Any, Optional
from backend.symbolic_reasoning.backward_chaining import run_backward_chaining
from backend.symbolic_reasoning.fact_store import FactStore
from backend.symbolic_reasoning.forward_chaining import run_forward_chaining
from backend.symbolic_reasoning.models import BackwardResult, ForwardResult, ReasoningConfig
from backend.symbolic_reasoning.rule_store import RuleStore


class ExpertSystemEngine:
    """Canonical neuro-symbolic reasoning engine."""

    def __init__(
        self,
        fact_store: Optional[FactStore] = None,
        rule_store: Optional[RuleStore] = None,
        configuration: Optional[ReasoningConfig] = None,
    ) -> None:
        self.fact_store = fact_store or FactStore()
        self.rule_store = rule_store or RuleStore()
        self.config = configuration or ReasoningConfig()

    def forward_chain(self) -> ForwardResult:
        return run_forward_chaining(self.fact_store, self.rule_store, self.config)

    def prove(self, subject: str, predicate: str, expected: Any) -> BackwardResult:
        return run_backward_chaining(subject, predicate, expected, self.fact_store, self.rule_store, self.config)

