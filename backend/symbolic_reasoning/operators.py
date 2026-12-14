"""
ProteonIQ - Centralized Three-Valued Logical Operator Registry
"""

from typing import Any
from backend.symbolic_reasoning.models import ConditionTruth

SUPPORTED_OPERATORS = {
    "eq", "neq", "gt", "gte", "lt", "lte", "in", "not_in", "contains", "exists", "not_exists"
}


def _is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def evaluate_operator(operator: str, actual: Any, expected: Any, has_fact: bool = True) -> ConditionTruth:
    """Evaluates an operator using three-valued logic (TRUE, FALSE, UNKNOWN)."""
    if operator not in SUPPORTED_OPERATORS:
        raise ValueError(f"Unsupported operator: '{operator}'")

    if operator == "exists":
        return ConditionTruth.TRUE if (has_fact and actual is not None) else ConditionTruth.UNKNOWN
    if operator == "not_exists":
        return ConditionTruth.TRUE if not has_fact else ConditionTruth.FALSE

    if not has_fact or actual is None:
        return ConditionTruth.UNKNOWN

    if operator == "eq":
        if isinstance(actual, str) and isinstance(expected, str):
            return ConditionTruth.TRUE if actual.lower() == expected.lower() else ConditionTruth.FALSE
        return ConditionTruth.TRUE if actual == expected else ConditionTruth.FALSE

    if operator == "neq":
        if isinstance(actual, str) and isinstance(expected, str):
            return ConditionTruth.TRUE if actual.lower() != expected.lower() else ConditionTruth.FALSE
        return ConditionTruth.TRUE if actual != expected else ConditionTruth.FALSE

    if operator in ("gt", "gte", "lt", "lte"):
        if not (_is_number(actual) and _is_number(expected)):
            raise TypeError(f"Numeric comparison '{operator}' requires numeric types, got {type(actual).__name__} and {type(expected).__name__}")
        if operator == "gt":
            return ConditionTruth.TRUE if actual > expected else ConditionTruth.FALSE
        if operator == "gte":
            return ConditionTruth.TRUE if actual >= expected else ConditionTruth.FALSE
        if operator == "lt":
            return ConditionTruth.TRUE if actual < expected else ConditionTruth.FALSE
        return ConditionTruth.TRUE if actual <= expected else ConditionTruth.FALSE

    if operator in ("in", "not_in"):
        if not isinstance(expected, (list, tuple, set)):
            raise TypeError(f"Membership operator '{operator}' requires a list/tuple/set")
        res = actual in expected
        return ConditionTruth.TRUE if (res if operator == "in" else not res) else ConditionTruth.FALSE

    if operator == "contains":
        if isinstance(actual, (list, tuple, set)):
            return ConditionTruth.TRUE if expected in actual else ConditionTruth.FALSE
        if isinstance(actual, str):
            return ConditionTruth.TRUE if str(expected) in actual else ConditionTruth.FALSE
        raise TypeError(f"Operator 'contains' requires list or str, got {type(actual).__name__}")

    return ConditionTruth.UNKNOWN

