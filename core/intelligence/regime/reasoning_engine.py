"""Reasoning engine for generating explainability chains and graphs."""

from __future__ import annotations

from core.intelligence.analysis.result import DepartmentDecision
from core.intelligence.regime.models import (
    MarketRegimeSnapshot,
    ReasoningEdge,
    ReasoningGraph,
    ReasoningNode,
)


class RegimeReasoningEngine:
    """Builds both linear reasoning chains and structured ReasoningGraph objects."""

    @staticmethod
    def build_reasoning(
        snapshot: MarketRegimeSnapshot, decisions: list[DepartmentDecision]
    ) -> tuple[list[str], ReasoningGraph]:
        chain = []
        nodes = []
        edges = []

        # Build nodes from department decisions
        for i, d in enumerate(decisions):
            node_id = f"node_{d.department_id}"
            finding = f"{d.department_name} bias is {d.market_bias.value}"
            nodes.append(
                ReasoningNode(
                    id=node_id,
                    label=d.department_name,
                    department=d.department_id,
                    finding=finding,
                )
            )
            chain.append(f"{d.department_name} -> {finding}")

            if i > 0:
                prev_id = f"node_{decisions[i-1].department_id}"
                edges.append(
                    ReasoningEdge(
                        source_id=prev_id,
                        target_id=node_id,
                        relationship="transmits_to",
                    )
                )

        # Append final regime conclusion node
        regime_node_id = "node_macro_regime"
        nodes.append(
            ReasoningNode(
                id=regime_node_id,
                label="Macro Regime Classifier",
                department="meta_regime",
                finding=f"Current Regime classified as {snapshot.economic_regime} ({snapshot.monetary_regime})",
            )
        )
        chain.append(f"Synthesized Regime -> {snapshot.economic_regime}")

        if decisions:
            edges.append(
                ReasoningEdge(
                    source_id=f"node_{decisions[-1].department_id}",
                    target_id=regime_node_id,
                    relationship="determines_regime",
                )
            )

        graph = ReasoningGraph(nodes=nodes, edges=edges)
        return chain, graph
