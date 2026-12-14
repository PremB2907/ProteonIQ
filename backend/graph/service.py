"""
ProteonIQ - Knowledge Graph Query, Context & Export Service
"""

import json
from typing import Any, Dict, List, Optional
import networkx as nx
from backend.graph.builder import EvidenceGraphBuilder
from backend.graph.models import GraphSnapshot


class KnowledgeGraphService:
    """Provides bounded queries, RAG context retrieval, exports, and ablation toggle."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.builder = EvidenceGraphBuilder()
        self._graph: Optional[nx.MultiDiGraph] = None
        self._snapshot: Optional[GraphSnapshot] = None

    def ensure_loaded(self) -> None:
        if not self.enabled:
            return
        if self._graph is None:
            self._graph, self._snapshot = self.builder.build()

    def get_snapshot(self) -> Optional[GraphSnapshot]:
        if not self.enabled:
            return None
        self.ensure_loaded()
        return self._snapshot

    def get_neighbourhood(self, node_id: str, max_nodes: int = 25) -> Dict[str, Any]:
        if not self.enabled:
            return {"enabled": False, "nodes": [], "edges": [], "truncated": False}
        self.ensure_loaded()
        if node_id not in self._graph:
            return {"enabled": True, "nodes": [], "edges": [], "truncated": False}

        neighbors = list(self._graph.predecessors(node_id)) + list(self._graph.successors(node_id))
        unique_nodes = [node_id] + list(dict.fromkeys(neighbors))[: max_nodes - 1]
        truncated = len(neighbors) + 1 > max_nodes

        sub = self._graph.subgraph(unique_nodes)
        edges = [
            {"source": u, "target": v, "key": k, **d}
            for u, v, k, d in sub.edges(keys=True, data=True)
        ]
        nodes = [{"node_id": n, **sub.nodes[n]} for n in sub.nodes]
        return {"enabled": True, "nodes": nodes, "edges": edges, "truncated": truncated}

    def export_json(self) -> str:
        if not self.enabled:
            return json.dumps({"enabled": False, "nodes": [], "edges": []})
        self.ensure_loaded()
        payload = {
            "snapshot": self._snapshot.model_dump() if self._snapshot else {},
            "nodes": [{"node_id": n, **self._graph.nodes[n]} for n in self._graph.nodes],
            "edges": [{"source": u, "target": v, **d} for u, v, d in self._graph.edges(data=True)],
        }
        return json.dumps(payload, indent=2)


graph_service = KnowledgeGraphService(enabled=True)

