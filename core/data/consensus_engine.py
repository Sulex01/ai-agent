"""Multi-Source Consensus Engine — CTO Upgrade 2."""

from __future__ import annotations

from collections import Counter
from core.data.models import CanonicalMarketData, ConsensusResult


class ConsensusEngine:
    """Determines the true value of an indicator across multiple providers."""

    @staticmethod
    def determine_consensus(datasets: list[CanonicalMarketData]) -> ConsensusResult:
        if not datasets:
            return ConsensusResult(
                indicator="Unknown",
                resolved_value=0.0,
                agreement_level="Missing",
                sources_used=[],
                conflicting_sources=[],
                reliability_ranking=0.0,
                explanation="No datasets provided."
            )

        indicator = datasets[0].indicator
        values = [d.actual for d in datasets]
        sources = [d.source for d in datasets]
        
        # Simple majority voting for numerical values
        # In a real system, would involve tolerance margins (e.g. 2.1 == 2.11)
        value_counts = Counter(values)
        most_common_value, count = value_counts.most_common(1)[0]
        
        if count == len(values):
            agreement = "Unanimous"
        elif count > len(values) / 2:
            agreement = "Majority"
        else:
            agreement = "Conflicting"
            
        conflicting = [d.source for d in datasets if d.actual != most_common_value]
        
        # Calculate a reliability ranking based on agreement and source quality
        avg_quality = sum(d.quality_score for d in datasets) / len(datasets)
        reliability = avg_quality if agreement == "Unanimous" else avg_quality * 0.8
        
        return ConsensusResult(
            indicator=indicator,
            resolved_value=most_common_value,
            agreement_level=agreement,
            sources_used=sources,
            conflicting_sources=conflicting,
            reliability_ranking=reliability,
            explanation=f"Resolved to {most_common_value} with {agreement} agreement among {len(datasets)} sources."
        )
