"""
ProteonIQ - Production-Grade Symbolic Expert System Engine
Implements FactBase, RuleBase, Forward Chaining, Backward Chaining, Conflict Resolution, and Explanation Engine.
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Set, Tuple

RULES_PATH = Path(__file__).parent.parent / "knowledge_base" / "rules.json"


class FactBase:
    """Working memory storing active biological and clinical facts as attribute-value pairs."""

    def __init__(self, initial_facts: Optional[Dict[str, Any]] = None):
        self._facts: Dict[str, Any] = {}
        if initial_facts:
            for k, v in initial_facts.items():
                self.assert_fact(k, v)

    def assert_fact(self, attribute: str, value: Any) -> bool:
        """Adds or updates a fact in working memory. Returns True if new/changed."""
        key = attribute.strip().lower()
        if self._facts.get(key) != value:
            self._facts[key] = value
            return True
        return False

    def get_fact(self, attribute: str) -> Any:
        return self._facts.get(attribute.strip().lower())

    def has_fact(self, attribute: str, operator: str, value: Any) -> bool:
        """Evaluates if a condition holds true in current fact base."""
        key = attribute.strip().lower()
        current_val = self._facts.get(key)

        if current_val is None:
            return False

        if operator == "==":
            if isinstance(current_val, str) and isinstance(value, str):
                return current_val.lower() == value.lower()
            return current_val == value
        elif operator == "!=":
            return current_val != value
        elif operator == "in":
            if isinstance(value, list):
                return current_val in value
            return str(current_val) in str(value)
        elif operator == "contains":
            if isinstance(current_val, list):
                return value in current_val
            return str(value) in str(current_val)

        return False

    def to_dict(self) -> Dict[str, Any]:
        return dict(self._facts)

    def clear(self) -> None:
        self._facts.clear()


class Rule:
    """Represents a single IF-THEN expert system rule."""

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

    def evaluate_conditions(self, fact_base: FactBase) -> Tuple[bool, List[str]]:
        """Evaluates all IF conditions against the fact base. Returns (is_satisfied, list_of_matched_strings)."""
        matched_details = []
        for cond in self.conditions:
            attr = cond["attribute"]
            op = cond["operator"]
            val = cond["value"]
            if fact_base.has_fact(attr, op, val):
                matched_details.append(f"'{attr}' {op} '{val}' (MATCHED: {fact_base.get_fact(attr)})")
            else:
                return False, []
        return True, matched_details


class RuleBase:
    """Manages knowledge base rules loaded from JSON."""

    def __init__(self, rules_file: Path = RULES_PATH):
        self.rules_file = rules_file
        self.rules: List[Rule] = []
        self.load_rules()

    def load_rules(self) -> None:
        if not self.rules_file.exists():
            print(f"[RuleBase] Warning: Rules file {self.rules_file} not found.")
            return

        with open(self.rules_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
            self.rules = [
                Rule(
                    rule_id=r.get("rule_id", "RULE_UNKNOWN"),
                    name=r.get("name", "Unnamed Rule"),
                    category=r.get("category", "General"),
                    conditions=r.get("conditions", []),
                    conclusions=r.get("conclusions", []),
                    explanation=r.get("explanation", "No explanation provided."),
                    evidence_level=r.get("evidence_level", "Level 1A (Clinical Standard)"),
                    pmids=r.get("pmids", []),
                )
                for r in payload.get("rules", [])
            ]


class InferenceStepTrace:
    """Records details of a single rule firing step during forward chaining."""

    def __init__(self, step_number: int, rule: Rule, matched_conditions: List[str], new_facts: Dict[str, Any]):
        self.step_number = step_number
        self.rule = rule
        self.matched_conditions = matched_conditions
        self.new_facts = new_facts


class ForwardChainingEngine:
    """Executes data-driven forward chaining inference."""

    def __init__(self, rule_base: RuleBase):
        self.rule_base = rule_base

    def run(self, fact_base: FactBase) -> Tuple[List[InferenceStepTrace], Dict[str, Any]]:
        """Iteratively fires matching rules until no further facts can be inferred."""
        fired_rule_ids: Set[str] = set()
        trace_history: List[InferenceStepTrace] = []
        step = 1

        while True:
            candidate_rules: List[Tuple[Rule, List[str]]] = []

            # 1. Match phase: find all unfired rules whose conditions hold true
            for rule in self.rule_base.rules:
                if rule.rule_id in fired_rule_ids:
                    continue

                is_matched, matched_details = rule.evaluate_conditions(fact_base)
                if is_matched:
                    candidate_rules.append((rule, matched_details))

            if not candidate_rules:
                break  # Halt: No more rules can fire

            # 2. Conflict Resolution phase: sort by specificity (number of conditions descending)
            candidate_rules.sort(key=lambda x: len(x[0].conditions), reverse=True)
            chosen_rule, matched_details = candidate_rules[0]

            # 3. Fire phase: assert conclusions into FactBase
            new_facts_asserted = {}
            for conc in chosen_rule.conclusions:
                attr = conc["attribute"]
                val = conc["value"]
                if fact_base.assert_fact(attr, val):
                    new_facts_asserted[attr] = val

            fired_rule_ids.add(chosen_rule.rule_id)
            trace_history.append(
                InferenceStepTrace(
                    step_number=step,
                    rule=chosen_rule,
                    matched_conditions=matched_details,
                    new_facts=new_facts_asserted,
                )
            )
            step += 1

        return trace_history, fact_base.to_dict()


class BackwardChainingEngine:
    """Executes goal-driven backward chaining inference to prove target hypotheses."""

    def __init__(self, rule_base: RuleBase):
        self.rule_base = rule_base

    def prove_hypothesis(
        self, target_attribute: str, target_value: Any, fact_base: FactBase, depth: int = 0
    ) -> Tuple[bool, List[str]]:
        """Recursively checks if target hypothesis is true or provable via rules."""
        indent = "  " * depth
        proof_log = []

        # Step 1: Check if already true in active FactBase
        if fact_base.has_fact(target_attribute, "==", target_value):
            proof_log.append(f"{indent}✅ FACT MATCH: '{target_attribute}' is already '{target_value}' in Fact Base.")
            return True, proof_log

        # Step 2: Find candidate rules that conclude target_attribute == target_value
        candidate_rules = []
        for rule in self.rule_base.rules:
            for conc in rule.conclusions:
                if conc["attribute"].lower() == target_attribute.lower():
                    if str(conc["value"]).lower() == str(target_value).lower():
                        candidate_rules.append(rule)
                        break

        if not candidate_rules:
            proof_log.append(f"{indent}❌ NO RULE CONCLUDES: '{target_attribute}' = '{target_value}'.")
            return False, proof_log

        # Step 3: Try to prove preconditions of candidate rules
        for rule in candidate_rules:
            proof_log.append(f"{indent}🔍 EVALUATING RULE: [{rule.rule_id}] '{rule.name}'...")
            rule_provable = True
            sub_logs = []

            for cond in rule.conditions:
                c_attr = cond["attribute"]
                c_val = cond["value"]

                # Recursively evaluate condition as sub-goal
                cond_satisfied, sub_log = self.prove_hypothesis(c_attr, c_val, fact_base, depth + 1)
                sub_logs.extend(sub_log)

                if not cond_satisfied:
                    rule_provable = False
                    break

            if rule_provable:
                proof_log.extend(sub_logs)
                proof_log.append(f"{indent}🎯 PROVEN: Rule [{rule.rule_id}] fired! Hypothesis '{target_attribute} = {target_value}' is TRUE.")
                return True, proof_log

        proof_log.append(f"{indent}❌ HYPOTHESIS UNPROVABLE: '{target_attribute}' = '{target_value}'.")
        return False, proof_log


# Pre-instantiated Expert System Singleton
rule_base = RuleBase()
forward_engine = ForwardChainingEngine(rule_base)
backward_engine = BackwardChainingEngine(rule_base)
