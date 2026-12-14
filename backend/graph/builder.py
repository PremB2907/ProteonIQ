"""
ProteonIQ - Evidence-Aware Knowledge Graph Builder
Constructs a NetworkX MultiDiGraph from the active knowledge base snapshot.
"""

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple
import networkx as nx
from backend.graph.models import (
    AssertionOrigin,
    GraphEdge,
    GraphNode,
    GraphSnapshot,
    NodeType,
    RelationType,
)

KB_DIR = Path(__file__).parent.parent.parent / "knowledge_base"


class EvidenceGraphBuilder:
    """Builds a deterministic, assertion-centric MultiDiGraph from knowledge_base/."""

    def __init__(self, kb_dir: Path = KB_DIR) -> None:
        self.kb_dir = kb_dir

    def _load_json(self, rel_path: str) -> Any:
        p = self.kb_dir / rel_path
        if not p.exists():
            return []
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)

    def build(self) -> Tuple[nx.MultiDiGraph, GraphSnapshot]:
        g = nx.MultiDiGraph()
        nodes: List[GraphNode] = []
        edges: List[GraphEdge] = []

        proteins = self._load_json("entities/proteins.json")
        genes = self._load_json("entities/genes.json")
        variants = self._load_json("entities/variants.json")
        evidences = self._load_json("evidence/evidence_records.json")
        rules = self._load_json("rules/biomedical_rules.json")

        for p in proteins:
            acc = p.get("uniprot_id")
            if not acc:
                continue
            nid = f"uniprot:{acc}"
            node = GraphNode(
                node_id=nid,
                node_type=NodeType.PROTEIN,
                label=p.get("symbol", acc),
                namespace="uniprot",
                source_id=acc,
                validation_status=p.get("validation", "UNVERIFIED"),
                metadata={"organism": p.get("organism"), "sequence_length": p.get("sequence_length")},
            )
            g.add_node(nid, **node.model_dump())
            nodes.append(node)

        for gene in genes:
            sym = gene.get("symbol")
            if not sym:
                continue
            gid = f"hgnc:{sym}"
            node = GraphNode(
                node_id=gid,
                node_type=NodeType.GENE,
                label=sym,
                namespace="hgnc",
                source_id=sym,
                validation_status="VERIFIED",
                metadata={"organism": gene.get("organism")},
            )
            g.add_node(gid, **node.model_dump())
            nodes.append(node)
            for acc in gene.get("associated_proteins", []):
                pid = f"uniprot:{acc}"
                if pid in g:
                    edge = GraphEdge(
                        assertion_id=f"ENC-{sym}-{acc}",
                        source_id=gid,
                        target_id=pid,
                        relation=RelationType.ENCODES,
                        origin=AssertionOrigin.SOURCE_ASSERTED,
                        source_provider="UniProtKB",
                        evidence_ids=[f"EV-UNIPROT-{acc}"],
                        validation_status="VERIFIED",
                    )
                    g.add_edge(gid, pid, key=edge.assertion_id, **edge.model_dump())
                    edges.append(edge)

        for v in variants:
            vid = v.get("clinvar_id")
            gsym = v.get("gene_symbol")
            if not vid:
                continue
            nid = f"clinvar:{vid}"
            node = GraphNode(
                node_id=nid,
                node_type=NodeType.VARIANT,
                label=v.get("title") or f"ClinVar:{vid}",
                namespace="clinvar",
                source_id=str(vid),
                validation_status="VERIFIED",
                metadata={
                    "clinical_significance": v.get("clinical_significance"),
                    "review_status": v.get("review_status"),
                    "protein_mapping_status": v.get("protein_mapping_status", "UNVERIFIED"),
                },
            )
            g.add_node(nid, **node.model_dump())
            nodes.append(node)
            if gsym and f"hgnc:{gsym}" in g:
                edge = GraphEdge(
                    assertion_id=f"VAR-{vid}-{gsym}",
                    source_id=nid,
                    target_id=f"hgnc:{gsym}",
                    relation=RelationType.VARIANT_OF_GENE,
                    origin=AssertionOrigin.SOURCE_ASSERTED,
                    source_provider="NCBI ClinVar",
                    evidence_ids=[f"clinvar:{vid}"],
                    validation_status="VERIFIED",
                    mapping_status=v.get("protein_mapping_status", "UNVERIFIED"),
                    limitations=["Gene-level association only; protein residue mapping is UNVERIFIED."],
                )
                g.add_edge(nid, f"hgnc:{gsym}", key=edge.assertion_id, **edge.model_dump())
                edges.append(edge)

        for ev in evidences:
            eid = ev.get("evidence_id")
            if not eid:
                continue
            nid = f"evidence:{eid}"
            node = GraphNode(
                node_id=nid,
                node_type=NodeType.EVIDENCE_RECORD,
                label=eid,
                namespace="evidence",
                source_id=eid,
                validation_status=ev.get("validation_status", "UNVERIFIED"),
                metadata={"provider": ev.get("source_provider")},
            )
            g.add_node(nid, **node.model_dump())
            nodes.append(node)

        for r in rules:
            rid = r.get("rule_id")
            if not rid:
                continue
            nid = f"rule:{rid}"
            node = GraphNode(
                node_id=nid,
                node_type=NodeType.INFERENCE_RULE,
                label=r.get("name", rid),
                namespace="rule",
                source_id=rid,
                validation_status=r.get("validation_status", "UNVERIFIED"),
            )
            g.add_node(nid, **node.model_dump())
            nodes.append(node)

        node_types = Counter(n.node_type.value for n in nodes)
        edge_types = Counter(e.relation.value for e in edges)
        sig_str = json.dumps(
            {
                "nodes": sorted(n.node_id for n in nodes),
                "edges": sorted(e.assertion_id for e in edges),
            },
            sort_keys=True,
        )
        sem_hash = hashlib.sha256(sig_str.encode("utf-8")).hexdigest()[:16]

        snapshot = GraphSnapshot(
            semantic_hash=sem_hash,
            node_count=g.number_of_nodes(),
            edge_count=g.number_of_edges(),
            node_type_counts=dict(node_types),
            edge_type_counts=dict(edge_types),
        )
        return g, snapshot

