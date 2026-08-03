"""Pricing Engine for evaluating market pricing and mispricing scores."""

from __future__ import annotations

from core.intelligence.expectations.models import MispricingScore, PricingAssessment, SurpriseAnalysis


class PricingEngine:
    """Evaluates asset pricing state and computes quantitative Mispricing Scores."""

    @staticmethod
    def evaluate_pricing(surprise: SurpriseAnalysis) -> PricingAssessment:
        z = surprise.standardized_surprise_zscore

        if z >= 2.0:
            status = "Completely Unexpected"
            mispricing_score_val = 95.0
            label = "Massively Underpriced"
            driver = "Extreme positive surprise caught market completely unpriced."
        elif z >= 1.0:
            status = "Underpriced"
            mispricing_score_val = 75.0
            label = "Moderately Underpriced"
            driver = "Positive surprise exceeds current pricing buffers."
        elif z >= -0.3 and z <= 0.3:
            status = "Fully Priced"
            mispricing_score_val = 48.0
            label = "Fairly Priced"
            driver = "Release matches current market pricing exactly."
        elif z <= -2.0:
            status = "Overpriced"
            mispricing_score_val = 15.0
            label = "Massively Overpriced"
            driver = "Markets priced in expansion prior to severe downside surprise."
        elif z < -0.3:
            status = "Partially Priced"
            mispricing_score_val = 30.0
            label = "Overpriced"
            driver = "Negative surprise forces repricing down."
        else:
            status = "Mostly Priced"
            mispricing_score_val = 50.0
            label = "Fairly Priced"
            driver = "Mild variance within priced expectations."

        mispricing = MispricingScore(
            score=round(mispricing_score_val, 1),
            label=label,
            primary_driver=driver,
        )

        return PricingAssessment(
            pricing_status=status,
            mispricing=mispricing,
            interest_rate_pricing=f"Rates market pricing adjustment level: {status}",
            bond_pricing=f"Bond yield curve repricing: {status}",
            fx_pricing=f"USD rate differential pricing: {status}",
            commodity_pricing=f"Commodity physical demand pricing: {status}",
            equity_pricing=f"Multiple valuation pricing: {status}",
            sector_pricing=f"Sector rotation pricing: {status}",
        )
