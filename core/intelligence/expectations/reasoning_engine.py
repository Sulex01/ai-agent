"""Reasoning Engine for building explainability graphs for market expectations."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.expectations.models import (
    ReasoningEdge,
    ReasoningGraph,
    ReasoningNode,
    SurpriseAnalysis,
)


class ExpectationReasoningEngine:
    """Builds a deterministic explainability graph mapping expectation transmission."""

    @staticmethod
    def build_graph(
        decisions: list[DepartmentDecision],
        surprise: SurpriseAnalysis,
    ) -> ReasoningGraph:
        nodes = []
        edges = []

        # 1. Consensus / Release Node
        n1_id = "node_consensus"
        nodes.append(
            ReasoningNode(
                id=n1_id,
                label="Consensus Forecast",
                department="expectations_consensus",
                finding=f"Forecast was {surprise.forecast_value}, Actual came in at {surprise.actual_value}",
            )
        )

        # 2. Surprise Node
        n2_id = "node_surprise"
        nodes.append(
            ReasoningNode(
                id=n2_id,
                label="Institutional Surprise",
                department="expectations_surprise",
                finding=f"Surprise Z-Score: {surprise.standardized_surprise_zscore:.2f} ({surprise.surprise_classification})",
            )
        )
        edges.append(ReasoningEdge(source_id=n1_id, target_id=n2_id, relationship="yields_surprise"))

        # 3. Department Nodes
        last_id = n2_id
        for d in decisions:
            node_id = f"node_{d.department_id}"
            nodes.append(
                ReasoningNode(
                    id=node_id,
                    label=d.department_name,
                    department=d.department_id,
                    finding=f"Bias: {d.market_bias.value}, Narrative: {d.narrative[:50] if d.narrative else 'N/A'}",
                )
            )
            edges.append(ReasoningEdge(source_id=last_id, target_id=node_id, relationship="transmits_to"))
            last_id = node_id

        # 4. Market Impact Node
        n_final_id = "node_market_expectation"
        nodes.append(
            ReasoningNode(
                id=n_final_id,
                label="Expectation Synthesis",
                department="meta_expectations",
                finding=f"Institutional Surprise Score: {surprise.institutional_surprise_score:.1f}",
            )
        )
        edges.append(ReasoningEdge(source_id=last_id, target_id=n_final_id, relationship="shapes_expectations"))

        return ReasoningGraph(nodes=nodes, edges=edges)
