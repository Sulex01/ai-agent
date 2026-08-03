"""Reporting Engine — aggregates the validation outputs into reports."""

from __future__ import annotations

from core.intelligence.validation.models import ValidationReport, InstitutionalScorecard, PerformanceMetrics, ConfidenceCalibration, DriftMetrics, DepartmentPerformance, RegimePerformance, RecommendationPerformance


class ReportingEngine:
    """Generates the final ValidationReport from all sub-engine outputs."""

    @staticmethod
    def generate_report(
        scorecard: InstitutionalScorecard,
        performance: PerformanceMetrics,
        calibration: ConfidenceCalibration,
        drift: DriftMetrics,
        department_rankings: list[DepartmentPerformance],
        regime_performance: list[RegimePerformance],
        strategy_performance: list[RecommendationPerformance]
    ) -> ValidationReport:
        
        # In a real system, these lists would be dynamically generated from historical database
        top_calls = ["Long USD during Q3 Late Expansion", "Short Gold prior to NFP surprise"]
        worst_calls = ["Long Bonds into Inflation Reacceleration"]
        mistakes = ["Structurally too bearish on US Growth"]

        return ValidationReport(
            scorecard=scorecard,
            overall_performance=performance,
            overall_calibration=calibration,
            drift=drift,
            department_rankings=department_rankings,
            regime_performance=regime_performance,
            strategy_performance=strategy_performance,
            top_winning_calls=top_calls,
            worst_calls=worst_calls,
            recurring_mistakes=mistakes
        )
