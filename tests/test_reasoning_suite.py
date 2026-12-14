import time
import pytest
from backend.symbolic_reasoning import (
    ConditionTruth,
    ExpertSystemEngine,
    FactStore,
    Polarity,
    ReasoningConfig,
    RuleStore,
    RuleValidationError,
    SupportStatus,
    TerminationStatus,
)
from backend.symbolic_reasoning.operators import evaluate_operator
from tests.fixtures.reasoning.cases import make_rule


def test_case01_multistep_forward_and_backward():
    fs = FactStore()
    fs.assert_fact("Entity1", "state", "A")
    rs = RuleStore([
        make_rule("R1", [{"subject": "Entity1", "predicate": "state", "operator": "eq", "value": "A"}], [{"subject": "Entity1", "predicate": "state", "value": "B"}]),
        make_rule("R2", [{"subject": "Entity1", "predicate": "state", "operator": "eq", "value": "B"}], [{"subject": "Entity1", "predicate": "state", "value": "C"}]),
    ])
    eng = ExpertSystemEngine(fs, rs)
    fwd = eng.forward_chain()
    assert fwd.termination_status == TerminationStatus.FIXED_POINT
    assert len(fwd.derived_facts) == 2
    bwd = eng.prove("Entity1", "state", "C")
    assert bwd.support_status == SupportStatus.SUPPORTED


def test_case02_and_03_cycle_termination():
    rs = RuleStore([
        make_rule("R1", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "A"}], [{"subject": "X", "predicate": "p", "value": "B"}]),
        make_rule("R2", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "B"}], [{"subject": "X", "predicate": "p", "value": "A"}]),
    ])
    # Case 02: A asserted
    fs2 = FactStore()
    fs2.assert_fact("X", "p", "A")
    fwd2 = ExpertSystemEngine(fs2, rs).forward_chain()
    assert fwd2.termination_status == TerminationStatus.FIXED_POINT
    assert len(fwd2.derived_facts) == 1  # B derived once

    # Case 03: No initial facts
    fs3 = FactStore()
    bwd3 = ExpertSystemEngine(fs3, rs).prove("X", "p", "B")
    assert bwd3.support_status == SupportStatus.INSUFFICIENT_EVIDENCE
    assert bwd3.metrics["cycles_detected"] >= 1


def test_case04_alternative_proof_path():
    fs = FactStore()
    fs.assert_fact("X", "p", "B")
    rs = RuleStore([
        make_rule("R1", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "A"}], [{"subject": "X", "predicate": "p", "value": "C"}]),
        make_rule("R2", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "B"}], [{"subject": "X", "predicate": "p", "value": "C"}]),
    ])
    bwd = ExpertSystemEngine(fs, rs).prove("X", "p", "C")
    assert bwd.support_status == SupportStatus.SUPPORTED


def test_case05_conflicting_evidence():
    fs = FactStore()
    fs.assert_fact("X", "p", "A")
    fs.assert_fact("X", "p", "B")
    rs = RuleStore([
        make_rule("R1", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "A"}], [{"subject": "X", "predicate": "p", "value": "C", "polarity": Polarity.POSITIVE}]),
        make_rule("R2", [{"subject": "X", "predicate": "p", "operator": "eq", "value": "B"}], [{"subject": "X", "predicate": "p", "value": "C", "polarity": Polarity.NEGATIVE}]),
    ])
    eng = ExpertSystemEngine(fs, rs)
    fwd = eng.forward_chain()
    assert len(fwd.contradictions) == 1
    bwd = eng.prove("X", "p", "C")
    assert bwd.support_status == SupportStatus.CONFLICTING_EVIDENCE


def test_case06_partial_antecedents_insufficient():
    fs = FactStore()
    fs.assert_fact("X", "a", 1)
    rs = RuleStore([
        make_rule("R1", [
            {"subject": "X", "predicate": "a", "operator": "eq", "value": 1},
            {"subject": "X", "predicate": "b", "operator": "eq", "value": 1},
        ], [{"subject": "X", "predicate": "c", "value": 1}])
    ])
    bwd = ExpertSystemEngine(fs, rs).prove("X", "c", 1)
    assert bwd.support_status == SupportStatus.INSUFFICIENT_EVIDENCE


def test_case07_inference_limit_incomplete():
    fs = FactStore()
    fs.assert_fact("X", "s", "A")
    rs = RuleStore([
        make_rule("R1", [{"subject": "X", "predicate": "s", "operator": "eq", "value": "A"}], [{"subject": "X", "predicate": "s", "value": "B"}]),
        make_rule("R2", [{"subject": "X", "predicate": "s", "operator": "eq", "value": "B"}], [{"subject": "X", "predicate": "s", "value": "C"}]),
    ])
    cfg = ReasoningConfig(max_steps=1)
    fwd = ExpertSystemEngine(fs, rs, cfg).forward_chain()
    assert fwd.termination_status == TerminationStatus.INCOMPLETE_REASONING


def test_case08_multiple_bindings_and_case09_evidence_merge():
    fs = FactStore()
    fs.assert_fact("E1", "tag", "go", evidence_refs=["PMID:1"])
    fs.assert_fact("E1", "tag", "go", evidence_refs=["PMID:2"])
    fs.assert_fact("E2", "tag", "go", evidence_refs=["PMID:3"])
    assert len(fs.all_facts()) == 2
    assert fs.query(subject="E1")[0].evidence_refs == ["PMID:1", "PMID:2"]

    rs = RuleStore([
        make_rule("R_VAR", [{"subject": "$e", "predicate": "tag", "operator": "eq", "value": "go"}], [{"subject": "$e", "predicate": "done", "value": True}])
    ])
    fwd = ExpertSystemEngine(fs, rs).forward_chain()
    assert len(fwd.derived_facts) == 2


def test_case10_operators_and_rule_validation():
    assert evaluate_operator("eq", None, 1, has_fact=False) == ConditionTruth.UNKNOWN
    assert evaluate_operator("gt", 10, 5, has_fact=True) == ConditionTruth.TRUE
    with pytest.raises(TypeError):
        evaluate_operator("gt", True, 5, has_fact=True)
    with pytest.raises(RuleValidationError):
        RuleStore([make_rule("BAD", [{"subject": "$x", "predicate": "p", "operator": "eq", "value": 1}], [{"subject": "$y", "predicate": "q", "value": 2}])])


def test_scalability_100_rules():
    fs = FactStore()
    fs.assert_fact("N", "step", 0)
    rules = [
        make_rule(f"R_{i}", [{"subject": "N", "predicate": "step", "operator": "eq", "value": i}], [{"subject": "N", "predicate": "step", "value": i + 1}])
        for i in range(100)
    ]
    t0 = time.monotonic()
    fwd = ExpertSystemEngine(fs, RuleStore(rules)).forward_chain()
    elapsed = time.monotonic() - t0
    assert len(fwd.derived_facts) == 100
    assert elapsed < 5.0

