"""Application service for knowledge graph operations."""

from __future__ import annotations

from core.intelligence.knowledge.models import KnowledgeGraphSnapshot, KnowledgeNode, KnowledgeRelationship
from tools.intelligence_graph import IntelligenceGraph


class KnowledgeService:
    """Builds typed knowledge snapshots from the intelligence graph."""

    def build_snapshot_from_graph(self, graph: IntelligenceGraph) -> KnowledgeGraphSnapshot:
        """Convert a thread-local intelligence graph into a typed snapshot."""
        exported = graph.export()
        nodes = [
            KnowledgeNode(
                name=str(node.get("name", "")),
                node_type=str(node.get("type", "entity")),
                description=f"weight={node.get('value', 1.0)}",
                confidence=min(float(node.get("value", 1.0)) * 20, 100.0),
            )
            for node in exported.get("nodes", [])
        ]
        relationships = [
            KnowledgeRelationship(
                source=str(link.get("source", "")),
                target=str(link.get("target", "")),
                relation=str(link.get("relation", "related")),
                strength=float(link.get("strength", 1.0)),
            )
            for link in exported.get("links", [])
        ]
        return KnowledgeGraphSnapshot(nodes=nodes, relationships=relationships)
