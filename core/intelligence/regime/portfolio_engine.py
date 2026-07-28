"""Portfolio Engine for generating macro portfolio tilts."""

from __future__ import annotations

from core.intelligence.regime.models import MarketRegimeSnapshot, PortfolioImplication


class PortfolioEngine:
    """Generates portfolio recommendations based on the classified macro regime."""

    @staticmethod
    def generate_implications(snapshot: MarketRegimeSnapshot) -> list[PortfolioImplication]:
        tilts = []

        if snapshot.economic_regime == "Late Expansion":
            tilts.append(PortfolioImplication(
                action="Overweight",
                target="USD",
                reasoning="USD benefits from high relative yields and late-cycle safe haven demand.",
                conviction=85.0
            ))
            tilts.append(PortfolioImplication(
                action="Underweight",
                target="Duration",
                reasoning="Restrictive monetary policy keeps short-term rate expectations elevated.",
                conviction=80.0
            ))
            tilts.append(PortfolioImplication(
                action="Rotate into",
                target="Defensive Sectors",
                reasoning="Utilities and Consumer Staples offer earnings stability during macro deceleration.",
                conviction=88.0
            ))
            tilts.append(PortfolioImplication(
                action="Reduce",
                target="Equity Beta",
                reasoning="Multiple compression risk increases as growth momentum peaks.",
                conviction=82.0
            ))
        elif snapshot.economic_regime == "Recession":
            tilts.append(PortfolioImplication(
                action="Increase",
                target="Cash & Short-Term Treasuries",
                reasoning="Capital preservation is paramount during earnings contractions.",
                conviction=92.0
            ))
            tilts.append(PortfolioImplication(
                action="Long",
                target="Gold",
                reasoning="Safe haven asset outperformance during systemic economic stress.",
                conviction=90.0
            ))
        else:  # Expansion / Recovery
            tilts.append(PortfolioImplication(
                action="Overweight",
                target="Cyclical Equities",
                reasoning="Earnings expansion drives broad equity outperformance.",
                conviction=88.0
            ))

        return tilts
