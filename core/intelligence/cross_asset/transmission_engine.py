"""Transmission Engine — generates 1st, 2nd, and 3rd order asset transmission chains."""

from __future__ import annotations

from core.intelligence.cross_asset.models import (
    AssetClass,
    AssetTransmission,
    TransmissionEdge,
    TransmissionGraph,
    TransmissionNode,
    TransmissionOrder,
)


class TransmissionEngine:
    """Computes deterministic multi-order cross-asset transmission chains."""

    def evaluate(
        self, executive_bias: str, primary_driver: str, regime: str
    ) -> tuple[list[AssetTransmission], TransmissionGraph]:
        """
        Maps a macro bias and regime into explicit 1st, 2nd, and 3rd order transmission effects.
        """
        is_hawkish = any(
            k in executive_bias.lower() or k in primary_driver.lower()
            for k in ["hawkish", "tightening", "hike", "inflation", "expansion"]
        )

        nodes: list[TransmissionNode] = []
        edges: list[TransmissionEdge] = []
        transmissions: list[AssetTransmission] = []

        if is_hawkish:
            # 1st order
            nodes.append(
                TransmissionNode(
                    node_id="NODE_2Y",
                    asset_class=AssetClass.RATES,
                    asset_symbol="US2Y",
                    description="US 2-Year Treasury Yield",
                    impact_direction="Bullish",
                    impact_magnitude=85.0,
                )
            )
            # 2nd order
            nodes.append(
                TransmissionNode(
                    node_id="NODE_USD",
                    asset_class=AssetClass.FX,
                    asset_symbol="USD",
                    description="US Dollar Index",
                    impact_direction="Bullish",
                    impact_magnitude=80.0,
                )
            )
            nodes.append(
                TransmissionNode(
                    node_id="NODE_GOLD",
                    asset_class=AssetClass.COMMODITIES,
                    asset_symbol="XAUUSD",
                    description="Gold Spot",
                    impact_direction="Bearish",
                    impact_magnitude=75.0,
                )
            )
            # 3rd order
            nodes.append(
                TransmissionNode(
                    node_id="NODE_EM_FX",
                    asset_class=AssetClass.FX,
                    asset_symbol="EM_FX",
                    description="Emerging Market Currencies",
                    impact_direction="Bearish",
                    impact_magnitude=70.0,
                )
            )
            nodes.append(
                TransmissionNode(
                    node_id="NODE_GROWTH_EQ",
                    asset_class=AssetClass.EQUITIES,
                    asset_symbol="NASDAQ",
                    description="Growth Equities / Tech",
                    impact_direction="Bearish",
                    impact_magnitude=75.0,
                )
            )

            # Edges
            edges.append(
                TransmissionEdge(
                    source_id="MACRO_DRIVER",
                    target_id="NODE_2Y",
                    order=TransmissionOrder.FIRST_ORDER,
                    mechanism="Rate Hike Expectations",
                    strength=90.0,
                    explanation="Hawkish policy directly drives short-end rate yields higher.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_2Y",
                    target_id="NODE_USD",
                    order=TransmissionOrder.SECOND_ORDER,
                    mechanism="Yield Differential Widening",
                    strength=85.0,
                    explanation="Higher US yields attract global capital, boosting USD.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_USD",
                    target_id="NODE_GOLD",
                    order=TransmissionOrder.SECOND_ORDER,
                    mechanism="Opportunity Cost & FX Correlation",
                    strength=80.0,
                    explanation="Stronger USD and higher real yields depress zero-yield Gold.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_USD",
                    target_id="NODE_EM_FX",
                    order=TransmissionOrder.THIRD_ORDER,
                    mechanism="Dollar Debt Squeeze",
                    strength=75.0,
                    explanation="Strong USD increases EM dollar debt servicing costs, weakening EM FX.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_2Y",
                    target_id="NODE_GROWTH_EQ",
                    order=TransmissionOrder.THIRD_ORDER,
                    mechanism="Equity Discount Rate Increase",
                    strength=75.0,
                    explanation="Higher discount rates lower the present value of future growth earnings.",
                )
            )

            transmissions.append(
                AssetTransmission(
                    asset="US2Y",
                    asset_class=AssetClass.RATES,
                    expected_direction="Bullish (Yield Up)",
                    first_order_effect="Rate hike expectations priced into front end.",
                    second_order_effect="Drives USD higher vs major currencies.",
                    third_order_effect="Tightens financial conditions globally.",
                    confidence=88.0,
                )
            )
            transmissions.append(
                AssetTransmission(
                    asset="USD",
                    asset_class=AssetClass.FX,
                    expected_direction="Bullish",
                    first_order_effect="Yield differential expansion.",
                    second_order_effect="Pressures Gold and commodities priced in USD.",
                    third_order_effect="Forces EM central banks to raise rates to defend currencies.",
                    confidence=85.0,
                )
            )
            transmissions.append(
                AssetTransmission(
                    asset="Gold",
                    asset_class=AssetClass.COMMODITIES,
                    expected_direction="Bearish",
                    first_order_effect="Real yield headwinds.",
                    second_order_effect="Outflows into short-duration cash/treasuries.",
                    third_order_effect="Supports defensive equity factor rotations.",
                    confidence=80.0,
                )
            )
        else:
            # Dovish / Easing
            nodes.append(
                TransmissionNode(
                    node_id="NODE_2Y",
                    asset_class=AssetClass.RATES,
                    asset_symbol="US2Y",
                    description="US 2-Year Treasury Yield",
                    impact_direction="Bearish",
                    impact_magnitude=85.0,
                )
            )
            nodes.append(
                TransmissionNode(
                    node_id="NODE_USD",
                    asset_class=AssetClass.FX,
                    asset_symbol="USD",
                    description="US Dollar Index",
                    impact_direction="Bearish",
                    impact_magnitude=80.0,
                )
            )
            nodes.append(
                TransmissionNode(
                    node_id="NODE_GOLD",
                    asset_class=AssetClass.COMMODITIES,
                    asset_symbol="XAUUSD",
                    description="Gold Spot",
                    impact_direction="Bullish",
                    impact_magnitude=85.0,
                )
            )

            edges.append(
                TransmissionEdge(
                    source_id="MACRO_DRIVER",
                    target_id="NODE_2Y",
                    order=TransmissionOrder.FIRST_ORDER,
                    mechanism="Rate Cut Expectations",
                    strength=90.0,
                    explanation="Dovish policy shifts drive front-end yields down.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_2Y",
                    target_id="NODE_USD",
                    order=TransmissionOrder.SECOND_ORDER,
                    mechanism="Yield Premium Decay",
                    strength=85.0,
                    explanation="Declining US yields erode the USD carry advantage.",
                )
            )
            edges.append(
                TransmissionEdge(
                    source_id="NODE_USD",
                    target_id="NODE_GOLD",
                    order=TransmissionOrder.THIRD_ORDER,
                    mechanism="Monetary Easing & Dollar Weakness",
                    strength=85.0,
                    explanation="Lower real rates and weaker USD drive non-fiat safe-haven demand.",
                )
            )

            transmissions.append(
                AssetTransmission(
                    asset="US2Y",
                    asset_class=AssetClass.RATES,
                    expected_direction="Bearish (Yield Down)",
                    first_order_effect="Rate cut pricing accelerates.",
                    second_order_effect="Erodes USD strength.",
                    third_order_effect="Loosens global financial conditions.",
                    confidence=86.0,
                )
            )
            transmissions.append(
                AssetTransmission(
                    asset="Gold",
                    asset_class=AssetClass.COMMODITIES,
                    expected_direction="Bullish",
                    first_order_effect="Lower real yields reduce opportunity cost.",
                    second_order_effect="Dollar weakness boosts non-USD demand.",
                    third_order_effect="Central banks increase reserve accumulation.",
                    confidence=85.0,
                )
            )

        graph = TransmissionGraph(
            nodes=nodes, edges=edges, primary_driver=primary_driver
        )
        return transmissions, graph
