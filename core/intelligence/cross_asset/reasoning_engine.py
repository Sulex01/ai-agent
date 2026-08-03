"""Reasoning Engine — builds the deterministic multi-step transmission reasoning graph."""

from __future__ import annotations

from core.intelligence.cross_asset.models import (
    ReasoningGraph,
    ReasoningNode,
    TransmissionOrder,
)


class ReasoningEngine:
    """Constructs explainable multi-step reasoning chains for cross-asset propagation."""

    def build(self, executive_bias: str, primary_driver: str) -> ReasoningGraph:
        nodes: list[ReasoningNode] = []
        is_hawkish = any(
            k in executive_bias.lower() or k in primary_driver.lower()
            for k in ["hawkish", "tightening", "hike", "inflation"]
        )

        if is_hawkish:
            nodes = [
                ReasoningNode(
                    step_number=1,
                    trigger=primary_driver,
                    affected_asset="Front-End Rates (US2Y)",
                    order=TransmissionOrder.FIRST_ORDER,
                    rationale="Rate hike expectations repriced higher on monetary hawkishness.",
                ),
                ReasoningNode(
                    step_number=2,
                    trigger="US2Y Yield Rally",
                    affected_asset="US Dollar Index (USD)",
                    order=TransmissionOrder.SECOND_ORDER,
                    rationale="Yield differential expansion attracts global capital flows into USD.",
                ),
                ReasoningNode(
                    step_number=3,
                    trigger="USD Strength & High Real Yields",
                    affected_asset="Gold Spot (XAUUSD)",
                    order=TransmissionOrder.SECOND_ORDER,
                    rationale="Zero-yielding assets suffer as real yields and USD appreciate.",
                ),
                ReasoningNode(
                    step_number=4,
                    trigger="USD Strength & Financial Tightening",
                    affected_asset="Emerging Market Currencies & Debt",
                    order=TransmissionOrder.THIRD_ORDER,
                    rationale="Dollar-denominated debt servicing costs rise for EM borrowers.",
                ),
                ReasoningNode(
                    step_number=5,
                    trigger="Rate-Driven Valuation Compression",
                    affected_asset="Growth Equities (NASDAQ)",
                    order=TransmissionOrder.THIRD_ORDER,
                    rationale="Higher discount rates lower present value of long-duration cash flows.",
                ),
                ReasoningNode(
                    step_number=6,
                    trigger="Factor Rotation to Defensive Value",
                    affected_asset="Financials & Healthcare Sectors",
                    order=TransmissionOrder.THIRD_ORDER,
                    rationale="Capital reallocates into net-interest margin beneficiaries and defensive health.",
                ),
            ]
            summary = (
                f"Hawkish Trigger ({primary_driver}) → 2Y Yield Up → USD Up → Gold Down → "
                "EM FX Down → Growth Equities Down → Value/Defensives Up."
            )
        else:
            nodes = [
                ReasoningNode(
                    step_number=1,
                    trigger=primary_driver,
                    affected_asset="Front-End Rates (US2Y)",
                    order=TransmissionOrder.FIRST_ORDER,
                    rationale="Rate cut pricing accelerates on dovish policy guidance.",
                ),
                ReasoningNode(
                    step_number=2,
                    trigger="US2Y Yield Decline",
                    affected_asset="US Dollar Index (USD)",
                    order=TransmissionOrder.SECOND_ORDER,
                    rationale="Yield carry premium erodes, leading to USD unwinding.",
                ),
                ReasoningNode(
                    step_number=3,
                    trigger="USD Weakness & Lower Real Rates",
                    affected_asset="Gold Spot (XAUUSD)",
                    order=TransmissionOrder.SECOND_ORDER,
                    rationale="Non-fiat safe havens rally as opportunity cost falls.",
                ),
                ReasoningNode(
                    step_number=4,
                    trigger="Easing Financial Conditions",
                    affected_asset="Growth Equities & Emerging Markets",
                    order=TransmissionOrder.THIRD_ORDER,
                    rationale="Lower discount rates and weaker USD spur risk-on asset expansion.",
                ),
            ]
            summary = (
                f"Dovish Trigger ({primary_driver}) → 2Y Yield Down → USD Down → Gold Up → "
                "Growth Equities & EM Up."
            )

        return ReasoningGraph(nodes=nodes, summary_chain=summary)
