"""Reasoning Engine — builds the cross-department explainability tree."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.decision.models import ReasoningGraph, ReasoningNode, ReasoningEdge, ConflictResolution


class ReasoningEngine:
    """Builds a deterministic reasoning graph for the institutional decision."""

    @staticmethod
    def build_graph(
        decisions: list[DepartmentDecision],
        conflict: ConflictResolution,
        regime: str,
    ) -> ReasoningGraph:
        nodes: list[ReasoningNode] = []
        edges: list[ReasoningEdge] = []

        # Root node: The final decision
        final_id = "node_final"
        nodes.append(ReasoningNode(
            id=final_id,
            label="Institutional Bias",
            source="Institutional Decision Engine",
            finding=f"Final bias is {conflict.resolved_bias.value} (Confidence: {conflict.weighted_confidence:.1f}%)",
            depth=0
        ))

        # Regime context node
        regime_id = "node_regime"
        nodes.append(ReasoningNode(
            id=regime_id,
            label="Market Regime",
            source="Market Regime Engine",
            finding=f"Current Regime: {regime}",
            depth=1
        ))
        edges.append(ReasoningEdge(source_id=regime_id, target_id=final_id, relationship="contextualizes"))

        # Add department nodes
        for i, dept in enumerate(decisions):
            dept_id = f"node_dept_{i}"
            nodes.append(ReasoningNode(
                id=dept_id,
                label=dept.department_name,
                source=dept.department_id,
                finding=f"{dept.market_bias.value} view driven by internal findings.",
                depth=2
            ))
            
            relationship = "supports" if dept.market_bias == conflict.resolved_bias else "conflicts with"
            edges.append(ReasoningEdge(source_id=dept_id, target_id=final_id, relationship=relationship))
            
            # Add top finding from each department if available
            if dept.findings:
                finding_id = f"node_finding_{i}"
                nodes.append(ReasoningNode(
                    id=finding_id,
                    label="Primary Finding",
                    source=dept.department_id,
                    finding=dept.findings[0].description,
                    depth=3
                ))
                edges.append(ReasoningEdge(source_id=finding_id, target_id=dept_id, relationship="drives"))

        return ReasoningGraph(nodes=nodes, edges=edges)
