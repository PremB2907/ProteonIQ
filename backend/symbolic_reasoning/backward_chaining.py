"""
ProteonIQ - Cycle-Safe, Four-State Backward Chaining Engine
"""

from typing import Any, List, Set, Tuple
from backend.symbolic_reasoning.fact_store import FactStore
from backend.symbolic_reasoning.models import (
    BackwardResult,
    ConditionTruth,
    Fact,
    Polarity,
    ProofNode,
    ReasoningConfig,
    SupportStatus,
    TerminationStatus,
)
from backend.symbolic_reasoning.operators import evaluate_operator
from backend.symbolic_reasoning.rule_store import RuleStore


def _prove_goal(
    subject: str,
    predicate: str,
    expected: Any,
    polarity: Polarity,
    fact_store: FactStore,
    rule_store: RuleStore,
    config: ReasoningConfig,
    active_goals: Set[str],
    depth: int,
    state: dict,
    operator: str = "eq",
) -> Tuple[bool, List[Fact], ProofNode]:
    goal_key = f"{subject.lower()}|{predicate.lower()}|{operator}|{repr(expected)}|{polarity.value}"
    goal_label = f"{subject}.{predicate} {operator} {expected} ({polarity.value})"

    if goal_key in active_goals:
        state["cycles"] += 1
        return False, [], ProofNode(goal=goal_label, status=SupportStatus.INSUFFICIENT_EVIDENCE, cycle_detected=True)

    if depth > config.max_proof_depth or state["explored"] >= config.max_explored_goals:
        state["truncated"] = True
        return False, [], ProofNode(goal=goal_label, status=SupportStatus.INSUFFICIENT_EVIDENCE)

    state["explored"] += 1

    # 1. Direct fact match (operator-aware)
    direct = []
    for f in fact_store.query(subject=subject, predicate=predicate, polarity=polarity):
        try:
            if evaluate_operator(operator, f.obj, expected, has_fact=True) == ConditionTruth.TRUE:
                direct.append(f)
        except TypeError:
            continue
    if direct:
        return True, direct, ProofNode(goal=goal_label, status=SupportStatus.SUPPORTED, supporting_fact_ids=[f.fact_id for f in direct])

    # 2. Candidate rules
    active_goals.add(goal_key)
    try:
        for rule in sorted(rule_store.get_enabled_rules(), key=lambda r: (-r.priority, r.rule_id)):
            matching_cons = [
                c for c in rule.consequents
                if c.predicate.lower() == predicate.lower()
                and c.polarity == polarity
                and c.value == expected
                and (c.subject == subject or c.subject.startswith("$"))
            ]
            if not matching_cons:
                continue

            all_ok = True
            sup_facts: List[Fact] = []
            children: List[ProofNode] = []
            for ant in rule.antecedents:
                ant_subj = subject if ant.subject.startswith("$") else ant.subject
                ok, sub_facts, child_node = _prove_goal(
                    ant_subj, ant.predicate, ant.value, ant.polarity,
                    fact_store, rule_store, config, active_goals, depth + 1, state,
                    operator=ant.operator,
                )
                children.append(child_node)
                if not ok:
                    all_ok = False
                    break
                sup_facts.extend(sub_facts)

            if all_ok:
                return True, sup_facts, ProofNode(
                    goal=goal_label,
                    status=SupportStatus.SUPPORTED,
                    rule_id=rule.rule_id,
                    supporting_fact_ids=[f.fact_id for f in sup_facts],
                    children=children,
                )
    finally:
        active_goals.discard(goal_key)

    return False, [], ProofNode(goal=goal_label, status=SupportStatus.INSUFFICIENT_EVIDENCE)


def run_backward_chaining(
    subject: str,
    predicate: str,
    expected: Any,
    fact_store: FactStore,
    rule_store: RuleStore,
    config: ReasoningConfig,
) -> BackwardResult:
    state = {"explored": 0, "cycles": 0, "truncated": False}
    pos_ok, pos_facts, pos_tree = _prove_goal(
        subject, predicate, expected, Polarity.POSITIVE,
        fact_store, rule_store, config, set(), 0, state
    )
    neg_ok, neg_facts, _ = _prove_goal(
        subject, predicate, expected, Polarity.NEGATIVE,
        fact_store, rule_store, config, set(), 0, state
    )

    if pos_ok and neg_ok:
        status = SupportStatus.CONFLICTING_EVIDENCE
    elif pos_ok:
        status = SupportStatus.SUPPORTED
    elif neg_ok:
        status = SupportStatus.CONTRADICTED
    else:
        status = SupportStatus.INSUFFICIENT_EVIDENCE

    term = TerminationStatus.INCOMPLETE_REASONING if state["truncated"] else (
        TerminationStatus.PROVEN if status != SupportStatus.INSUFFICIENT_EVIDENCE else TerminationStatus.UNPROVEN
    )

    return BackwardResult(
        hypothesis={"subject": subject, "predicate": predicate, "value": expected},
        support_status=status,
        supporting_evidence=pos_facts,
        contradictory_evidence=neg_facts,
        proof_tree=pos_tree,
        explored_goals=state["explored"],
        termination_status=term,
        metrics={"explored_goals": state["explored"], "cycles_detected": state["cycles"]},
    )

