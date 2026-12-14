"""
ProteonIQ - Canonical Knowledge Base Loader
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from backend.symbolic_reasoning import FactStore, OriginType, Polarity, Rule, RuleStore

KB_DIR = Path(__file__).parent.parent / "knowledge_base"


class KnowledgeBaseLoader:
    """Loads versioned knowledge_base/manifest.json, entities, and rules into FactStore/RuleStore."""

    def __init__(self, kb_dir: Path = KB_DIR) -> None:
        self.kb_dir = kb_dir
        self._cached_manifest: Optional[Dict[str, Any]] = None

    def load_manifest(self) -> Dict[str, Any]:
        manifest_path = self.kb_dir / "manifest.json"
        if not manifest_path.exists():
            return {"version": "0.0.0", "counts": {}}
        with open(manifest_path, "r", encoding="utf-8") as f:
            self._cached_manifest = json.load(f)
        return self._cached_manifest

    def load_entities(self, entity_type: str) -> List[Dict[str, Any]]:
        path = self.kb_dir / "entities" / f"{entity_type}.json"
        if not path.exists():
            return []
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else data.get("records", [])

    def populate_fact_store(self, fact_store: Optional[FactStore] = None) -> FactStore:
        fs = fact_store or FactStore()
        for p in self.load_entities("proteins"):
            acc = p.get("uniprot_id")
            if not acc:
                continue
            subj = f"UniProt:{acc}"
            fs.assert_fact(subj, "has_symbol", p.get("symbol", ""), Polarity.POSITIVE, [f"UniProtKB:{acc}"], "UniProtKB", "VERIFIED", OriginType.CURATED)
            fs.assert_fact(subj, "has_organism", p.get("organism", ""), Polarity.POSITIVE, [f"UniProtKB:{acc}"], "UniProtKB", "VERIFIED", OriginType.CURATED)
            fs.assert_fact(subj, "has_sequence_length", p.get("sequence_length", 0), Polarity.POSITIVE, [f"UniProtKB:{acc}"], "UniProtKB", "VERIFIED", OriginType.CURATED)
        return fs

    def load_rule_store(self) -> RuleStore:
        rs = RuleStore()
        rules_path = self.kb_dir / "rules" / "biomedical_rules.json"
        if not rules_path.exists():
            return rs
        with open(rules_path, "r", encoding="utf-8") as f:
            raw_rules = json.load(f)
        for r in raw_rules:
            rule = Rule(**r)
            if rule.enabled:
                rs.add_rule(rule)
        return rs


kb_loader = KnowledgeBaseLoader()

