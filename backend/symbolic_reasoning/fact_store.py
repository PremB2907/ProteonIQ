"""
ProteonIQ - Multi-Valued, Provenance-Preserving Fact Store (with Predicate Indexing)
"""

import hashlib
from typing import Any, Dict, List, Optional
from backend.symbolic_reasoning.models import Fact, OriginType, Polarity


class FactStore:
    """Stores multiple facts per (subject, predicate) without overwriting contradictions."""

    def __init__(self, initial_facts: Optional[List[Fact]] = None) -> None:
        self._facts: Dict[str, Fact] = {}
        self._semantic_index: Dict[str, str] = {}
        self._by_predicate: Dict[str, List[Fact]] = {}
        if initial_facts:
            for f in initial_facts:
                self.add_fact(f)

    @staticmethod
    def _semantic_key(subject: str, predicate: str, obj: Any, polarity: Polarity) -> str:
        raw = f"{subject.strip().lower()}|{predicate.strip().lower()}|{repr(obj)}|{polarity.value}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def add_fact(self, fact: Fact) -> Fact:
        skey = self._semantic_key(fact.subject, fact.predicate, fact.obj, fact.polarity)
        if skey in self._semantic_index:
            existing = self._facts[self._semantic_index[skey]]
            for ref in fact.evidence_refs:
                if ref not in existing.evidence_refs:
                    existing.evidence_refs.append(ref)
            return existing
        self._facts[fact.fact_id] = fact
        self._semantic_index[skey] = fact.fact_id
        self._by_predicate.setdefault(fact.predicate.lower(), []).append(fact)
        return fact

    def assert_fact(
        self,
        subject: str,
        predicate: str,
        obj: Any,
        polarity: Polarity = Polarity.POSITIVE,
        evidence_refs: Optional[List[str]] = None,
        source_provider: str = "User",
        validation_status: str = "UNVERIFIED",
        origin: OriginType = OriginType.ASSERTED,
        derivation: Optional[Dict[str, Any]] = None,
    ) -> Fact:
        skey = self._semantic_key(subject, predicate, obj, polarity)
        fact = Fact(
            fact_id=f"fact_{skey}",
            subject=subject,
            predicate=predicate,
            obj=obj,
            polarity=polarity,
            evidence_refs=list(evidence_refs or []),
            source_provider=source_provider,
            validation_status=validation_status,
            origin=origin,
            derivation=derivation,
        )
        return self.add_fact(fact)

    def all_facts(self) -> List[Fact]:
        return list(self._facts.values())

    def query(
        self,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        polarity: Optional[Polarity] = None,
        origin: Optional[OriginType] = None,
    ) -> List[Fact]:
        pool = self._by_predicate.get(predicate.lower(), []) if predicate is not None else self._facts.values()
        results = []
        for f in pool:
            if subject is not None and f.subject.lower() != subject.lower():
                continue
            if polarity is not None and f.polarity != polarity:
                continue
            if origin is not None and f.origin != origin:
                continue
            results.append(f)
        return results

    def find_contradictions(self) -> List[Dict[str, Any]]:
        contradictions = []
        pos_facts = [f for f in self._facts.values() if f.polarity == Polarity.POSITIVE]
        for pf in pos_facts:
            negs = [
                nf for nf in self._by_predicate.get(pf.predicate.lower(), [])
                if nf.polarity == Polarity.NEGATIVE
                and nf.subject.lower() == pf.subject.lower()
                and nf.obj == pf.obj
            ]
            if negs:
                contradictions.append({"positive": pf.fact_id, "negative": [n.fact_id for n in negs], "subject": pf.subject, "predicate": pf.predicate, "obj": pf.obj})
        return contradictions
