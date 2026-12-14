"""
ProteonIQ - Validated Rule Store
"""

from typing import List, Set
from backend.symbolic_reasoning.models import Rule
from backend.symbolic_reasoning.operators import SUPPORTED_OPERATORS


class RuleValidationError(ValueError):
    pass


class RuleStore:
    """Stores and validates formal symbolic rules."""

    def __init__(self, rules: List[Rule] | None = None) -> None:
        self._rules: List[Rule] = []
        self._rule_ids: Set[str] = set()
        if rules:
            for r in rules:
                self.add_rule(r)

    def validate_rule(self, rule: Rule) -> None:
        if rule.rule_id in self._rule_ids:
            raise RuleValidationError(f"Duplicate rule_id: '{rule.rule_id}'")
        if not rule.antecedents:
            raise RuleValidationError(f"Rule '{rule.rule_id}' must have at least one antecedent.")
        if not rule.consequents:
            raise RuleValidationError(f"Rule '{rule.rule_id}' must have at least one consequent.")
        if rule.priority < 0:
            raise RuleValidationError(f"Rule '{rule.rule_id}' has invalid priority: {rule.priority}")

        bound_vars: Set[str] = set()
        for ant in rule.antecedents:
            if ant.operator not in SUPPORTED_OPERATORS:
                raise RuleValidationError(f"Rule '{rule.rule_id}' uses unsupported operator: '{ant.operator}'")
            if ant.subject.startswith("$"):
                bound_vars.add(ant.subject)

        for cons in rule.consequents:
            if cons.subject.startswith("$") and cons.subject not in bound_vars:
                raise RuleValidationError(f"Rule '{rule.rule_id}' has unbound consequent variable: '{cons.subject}'")

    def add_rule(self, rule: Rule) -> None:
        self.validate_rule(rule)
        self._rules.append(rule)
        self._rule_ids.add(rule.rule_id)

    def get_enabled_rules(self) -> List[Rule]:
        return [r for r in self._rules if r.enabled]

    def all_rules(self) -> List[Rule]:
        return list(self._rules)

