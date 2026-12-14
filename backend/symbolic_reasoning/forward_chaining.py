"""
ProteonIQ - Deterministic Forward Chaining Engine (Predicate-Indexed)
"""

import time
from typing import Dict, List, Set, Tuple
from backend.symbolic_reasoning.fact_store import FactStore
from backend.symbolic_reasoning.models import (
    ConditionTruth,
    Fact,
    ForwardResult,
    InferenceStep,
    OriginType,
    ReasoningConfig,
    Rule,
    TerminationStatus,
)
from backend.symbolic_reasoning.operators import evaluate_operator
from backend.symbolic_reasoning.rule_store import RuleStore


def _match_antecedents(rule: Rule, fact_store: FactStore) -> List[Tuple[Dict[str, str], List[Fact]]]:
    """Finds all valid variable bindings and supporting facts for a rule's antecedents."""
    partials: List[Tuple[Dict[str, str], List[Fact]]] = [({}, [])]

    for ant in rule.antecedents:
        next_partials: List[Tuple[Dict[str, str], List[Fact]]] = []
        for bindings, sup_facts in partials:
            subj = bindings.get(ant.subject, ant.subject) if ant.subject.startswith("$") else ant.subject
            if ant.subject.startswith("$") and ant.subject not in bindings:
                candidates = fact_store.query(predicate=ant.predicate, polarity=ant.polarity)
                for f in candidates:
                    if evaluate_operator(ant.operator, f.obj, ant.value, has_fact=True) == ConditionTruth.TRUE:
                        nb = dict(bindings)
                        nb[ant.subject] = f.subject
                        next_partials.append((nb, sup_facts + [f]))
            else:
                candidates = fact_store.query(subject=subj, predicate=ant.predicate, polarity=ant.polarity)
                if not candidates:
                    if evaluate_operator(ant.operator, None, ant.value, has_fact=False) == ConditionTruth.TRUE:
                        next_partials.append((dict(bindings), list(sup_facts)))
                else:
                    for f in candidates:
                        if evaluate_operator(ant.operator, f.obj, ant.value, has_fact=True) == ConditionTruth.TRUE:
                            next_partials.append((dict(bindings), sup_facts + [f]))
        partials = next_partials
        if not partials:
            break
    return partials


def run_forward_chaining(fact_store: FactStore, rule_store: RuleStore, config: ReasoningConfig) -> ForwardResult:
    initial_count = len(fact_store.all_facts())
    fired_activations: Set[str] = set()
    derived_facts: List[Fact] = []
    trace: List[InferenceStep] = []
    activated_rules: List[str] = []
    step = 0
    dup_prevented = 0
    termination = TerminationStatus.FIXED_POINT
    warnings: List[str] = []

    enabled_rules = rule_store.get_enabled_rules()
    # Index rules by predicate for fast incremental agenda updates
    pred_to_rules: Dict[str, List[Rule]] = {}
    not_exists_rules: List[Rule] = []
    for r in enabled_rules:
        if any(a.operator == "not_exists" for a in r.antecedents):
            not_exists_rules.append(r)
        for a in r.antecedents:
            pred_to_rules.setdefault(a.predicate.lower(), []).append(r)

    dirty_preds: Set[str] = {f.predicate.lower() for f in fact_store.all_facts()}
    cached_agenda: Dict[str, Tuple[Tuple[int, int, str, str], Rule, Dict[str, str], List[Fact]]] = {}

    while True:
        # Evaluate only rules whose predicate is dirty or has not_exists
        rules_to_check: List[Rule] = list(not_exists_rules)
        seen_rids: Set[str] = {r.rule_id for r in not_exists_rules}
        for dp in dirty_preds:
            for r in pred_to_rules.get(dp, []):
                if r.rule_id not in seen_rids:
                    rules_to_check.append(r)
                    seen_rids.add(r.rule_id)
        dirty_preds.clear()

        for rule in rules_to_check:
            for bindings, sup_facts in _match_antecedents(rule, fact_store):
                bkey = "|".join(f"{k}={v}" for k, v in sorted(bindings.items()))
                act_key = f"{rule.rule_id}::{bkey}"
                if act_key in fired_activations:
                    dup_prevented += 1
                    continue
                sort_key = (-rule.priority, -len(rule.antecedents), rule.rule_id, bkey)
                cached_agenda[act_key] = (sort_key, rule, bindings, sup_facts)

        if not cached_agenda:
            break

        if step >= config.max_steps:
            termination = TerminationStatus.INCOMPLETE_REASONING
            warnings.append(f"Reached max_steps limit ({config.max_steps}).")
            break
        if len(derived_facts) >= config.max_derived_facts:
            termination = TerminationStatus.INCOMPLETE_REASONING
            warnings.append(f"Reached max_derived_facts limit ({config.max_derived_facts}).")
            break

        best_key = min(cached_agenda, key=lambda k: cached_agenda[k][0])
        _, chosen_rule, bindings, sup_facts = cached_agenda.pop(best_key)
        t0 = time.monotonic()
        fired_activations.add(best_key)

        step += 1
        new_fact_ids: List[str] = []
        ev_refs = list(chosen_rule.evidence_refs)
        for sf in sup_facts:
            for r in sf.evidence_refs:
                if r not in ev_refs:
                    ev_refs.append(r)

        for cons in chosen_rule.consequents:
            c_subj = bindings.get(cons.subject, cons.subject) if cons.subject.startswith("$") else cons.subject
            existing_before = len(fact_store.all_facts())
            fact = fact_store.assert_fact(
                subject=c_subj,
                predicate=cons.predicate,
                obj=cons.value,
                polarity=cons.polarity,
                evidence_refs=ev_refs,
                source_provider="SymbolicForwardChaining",
                validation_status="UNVERIFIED",
                origin=OriginType.DERIVED,
                derivation={
                    "rule_id": chosen_rule.rule_id,
                    "rule_version": chosen_rule.version,
                    "supporting_fact_ids": [f.fact_id for f in sup_facts],
                },
            )
            if len(fact_store.all_facts()) > existing_before:
                derived_facts.append(fact)
                dirty_preds.add(cons.predicate.lower())
            new_fact_ids.append(fact.fact_id)

        activated_rules.append(chosen_rule.rule_id)
        if config.enable_trace:
            trace.append(
                InferenceStep(
                    step_number=step,
                    rule_id=chosen_rule.rule_id,
                    rule_name=chosen_rule.name,
                    rule_version=chosen_rule.version,
                    bindings=bindings,
                    supporting_fact_ids=[f.fact_id for f in sup_facts],
                    derived_fact_ids=new_fact_ids,
                    evidence_refs=ev_refs,
                    duration_ms=round((time.monotonic() - t0) * 1000, 3),
                )
            )

    return ForwardResult(
        initial_fact_count=initial_count,
        derived_facts=derived_facts,
        activated_rules=activated_rules,
        trace=trace,
        contradictions=fact_store.find_contradictions(),
        warnings=warnings,
        termination_status=termination,
        metrics={
            "steps_executed": step,
            "facts_derived": len(derived_facts),
            "rules_activated": len(activated_rules),
            "duplicate_activations_prevented": dup_prevented,
        },
    )
