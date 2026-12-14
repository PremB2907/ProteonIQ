"""
ProteonIQ - Expert System Compatibility Facade
Delegates all symbolic reasoning to the canonical backend.symbolic_reasoning engine.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from backend.symbolic_reasoning import (
    Antecedent,
    Consequent,
    ExpertSystemEngine,
    FactStore,
    Polarity,
    Rule as CanonicalRule,
    RuleStore,
    SupportStatus,
)

RULES_PATH = Path(__file__).parent.parent / "knowledge_base" / "rules.json"
_OP_MAP = {"==": "eq", "!=": "neq", "in": "in", "contains": "contains"}


class FactBase:
    """Compatibility wrapper around canonical FactStore."""

    def __init__(self, initial_facts: Optional[Dict[str, Any]] = None):
        self.store = FactStore()
        self._facts: Dict[str, Any] = {}
        if initial_facts:
            for k, v in initial_facts.items():
                self.assert_fact(k, v)

    def assert_fact(self, attribute: str, value: Any) -> bool:
        key = attribute.strip().lower()
        changed = self._facts.get(key) != value
        self._facts[key] = value
        self.store.assert_fact(subject="ActiveEntity", predicate=key, obj=value, polarity=Polarity.POSITIVE)
        return changed

    def get_fact(self, attribute: str) -> Any:
        return self._facts.get(attribute.strip().lower())

    def has_fact(self, attribute: str, operator: str, value: Any) -> bool:
        cur = self.get_fact(attribute)
        if cur is None:
            return False
        if operator == "==":
            return cur.lower() == value.lower() if isinstance(cur, str) and isinstance(value, str) else cur == value
        if operator == "!=":
            return cur != value
        if operator == "in":
            return cur in value if isinstance(value, list) else str(cur) in str(value)
        if operator == "contains":
            return value in cur if isinstance(cur, list) else str(value) in str(cur)
        return False

    def to_dict(self) -> Dict[str, Any]:
        return dict(self._facts)

    def clear(self) -> None:
        self._facts.clear()
        self.store = FactStore()


class Rule:
    """Compatibility wrapper around canonical Rule."""

    def __init__(
        self,
        rule_id: str,
        name: str,
        category: str,
        conditions: List[Dict[str, Any]],
        conclusions: List[Dict[str, Any]],
        explanation: str,
        evidence_level: str,
        pmids: List[str],
    ):
        self.rule_id = rule_id
        self.name = name
        self.category = category
        self.conditions = conditions
        self.conclusions = conclusions
        self.explanation = explanation
        self.evidence_level = evidence_level
        self.pmids = pmids

    def to_canonical(self) -> CanonicalRule:
        ants = [
            Antecedent(
                subject="ActiveEntity",
                predicate=c["attribute"].strip().lower(),
                operator=_OP_MAP.get(c["operator"], "eq"),
                value=c["value"],
            )
            for c in self.conditions
        ]
        cons = [
            Consequent(
                subject="ActiveEntity",
                predicate=c["attribute"].strip().lower(),
                value=c["value"],
            )
            for c in self.conclusions
        ]
        return CanonicalRule(
            rule_id=self.rule_id,
            name=self.name,
            description=self.explanation,
            antecedents=ants,
            consequents=cons,
            evidence_refs=[f"PMID:{p}" for p in self.pmids],
        )


class RuleBase:
    """Loads legacy rules.json into canonical RuleStore."""

    def __init__(self, rules_file: Path = RULES_PATH):
        self.rules_file = rules_file
        self.rules: List[Rule] = []
        self.store = RuleStore()
        self.load_rules()

    def load_rules(self) -> None:
        if not self.rules_file.exists():
            return
        with open(self.rules_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        for r in payload.get("rules", []):
            leg = Rule(
                rule_id=r.get("rule_id", "RULE_UNKNOWN"),
                name=r.get("name", "Unnamed Rule"),
                category=r.get("category", "General"),
                conditions=r.get("conditions", []),
                conclusions=r.get("conclusions", []),
                explanation=r.get("explanation", ""),
                evidence_level=r.get("evidence_level", "UNVERIFIED"),
                pmids=r.get("pmids", []),
            )
            self.rules.append(leg)
            self.store.add_rule(leg.to_canonical())


class InferenceStepTrace:
    def __init__(self, step_number: int, rule: Rule, matched_conditions: List[str], new_facts: Dict[str, Any]):
        self.step_number = step_number
        self.rule = rule
        self.matched_conditions = matched_conditions
        self.new_facts = new_facts


class ForwardChainingEngine:
    """Delegates forward chaining to canonical ExpertSystemEngine."""

    def __init__(self, rule_base: RuleBase):
        self.rule_base = rule_base

    def run(self, fact_base: FactBase) -> Tuple[List[InferenceStepTrace], Dict[str, Any]]:
        engine = ExpertSystemEngine(fact_store=fact_base.store, rule_store=self.rule_base.store)
        result = engine.forward_chain()
        rule_map = {r.rule_id: r for r in self.rule_base.rules}
        traces: List[InferenceStepTrace] = []
        for step in result.trace:
            leg_rule = rule_map.get(step.rule_id)
            if not leg_rule:
                continue
            new_facts = {}
            for fid in step.derived_fact_ids:
                for f in fact_base.store.all_facts():
                    if f.fact_id == fid:
                        new_facts[f.predicate] = f.obj
                        fact_base._facts[f.predicate] = f.obj
            traces.append(
                InferenceStepTrace(
                    step_number=step.step_number,
                    rule=leg_rule,
                    matched_conditions=[f"Rule {step.rule_id} fired"],
                    new_facts=new_facts,
                )
            )
        return traces, fact_base.to_dict()


class BackwardChainingEngine:
    """Delegates backward chaining to canonical ExpertSystemEngine."""

    def __init__(self, rule_base: RuleBase):
        self.rule_base = rule_base

    def prove_hypothesis(
        self, target_attribute: str, target_value: Any, fact_base: FactBase, depth: int = 0
    ) -> Tuple[bool, List[str]]:
        engine = ExpertSystemEngine(fact_store=fact_base.store, rule_store=self.rule_base.store)
        res = engine.prove("ActiveEntity", target_attribute.strip().lower(), target_value)
        proven = res.support_status == SupportStatus.SUPPORTED
        log = [f"Status: {res.support_status.value} (explored={res.explored_goals})"]
        return proven, log


rule_base = RuleBase()
forward_engine = ForwardChainingEngine(rule_base)
backward_engine = BackwardChainingEngine(rule_base)
