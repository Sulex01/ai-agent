"""Market Validation Engine — orchestrates the entire validation pipeline."""

from __future__ import annotations

from core.intelligence.decision.models import InstitutionalDecision
from core.intelligence.validation.models import MarketOutcome, ValidationReport, PredictionRecord

from core.intelligence.validation.prediction_version_engine import PredictionVersionEngine
from core.intelligence.validation.prediction_tracker import PredictionTrackerEngine
from core.intelligence.validation.market_outcome_engine import MarketOutcomeEngine
from core.intelligence.validation.accuracy_engine import AccuracyEngine
from core.intelligence.validation.pnl_engine import PnLEngine
from core.intelligence.validation.confidence_calibration import ConfidenceCalibrationEngine
from core.intelligence.validation.department_calibration_engine import DepartmentCalibrationEngine
from core.intelligence.validation.attribution_engine import AttributionEngine
from core.intelligence.validation.bias_engine import BiasEngine
from core.intelligence.validation.department_performance_engine import DepartmentPerformanceEngine
from core.intelligence.validation.regime_performance_engine import RegimePerformanceEngine
from core.intelligence.validation.recommendation_performance_engine import RecommendationPerformanceEngine
from core.intelligence.validation.drift_engine import DriftEngine
from core.intelligence.validation.performance_engine import PerformanceEngine
from core.intelligence.validation.scorecard_engine import ValidationScorecardEngine
from core.intelligence.validation.reporting_engine import ReportingEngine


class MarketValidationEngine:
    """The central validation orchestrator for FIOS."""

    def __init__(self) -> None:
        self.version_engine = PredictionVersionEngine()
        self.tracker_engine = PredictionTrackerEngine(self.version_engine)
        self.outcome_engine = MarketOutcomeEngine()
        self.accuracy_engine = AccuracyEngine()
        self.pnl_engine = PnLEngine()
        self.confidence_calibrator = ConfidenceCalibrationEngine()
        self.department_calibrator = DepartmentCalibrationEngine()
        self.attribution_engine = AttributionEngine()
        self.bias_engine = BiasEngine()
        self.department_perf_engine = DepartmentPerformanceEngine()
        self.regime_perf_engine = RegimePerformanceEngine()
        self.strategy_perf_engine = RecommendationPerformanceEngine()
        self.drift_engine = DriftEngine()
        self.performance_engine = PerformanceEngine()
        self.scorecard_engine = ValidationScorecardEngine()
        self.reporting_engine = ReportingEngine()
        
        self.active_predictions: list[PredictionRecord] = []
        self.resolved_outcomes: list[tuple[PredictionRecord, MarketOutcome]] = []

    def track_decision(self, decision: InstitutionalDecision) -> PredictionRecord:
        """Records a decision into the tracking database without evaluating it."""
        record = self.tracker_engine.track(decision)
        self.active_predictions.append(record)
        return record

    def validate_batch(self, outcomes: list[MarketOutcome]) -> ValidationReport:
        """Runs the validation pipeline against a batch of market outcomes."""
        
        # Simplified batch logic for demo purposes
        # In a real system, outcomes would match specific predictions
        if not self.active_predictions:
            # Generate empty report if nothing to validate
            pass
            
        # Example processing pipeline
        performance = self.performance_engine.compute_overall_performance(self.active_predictions)
        
        calibration = self.confidence_calibrator.calibrate(
            entity_name="Overall System",
            stated_confidence_avg=85.0,
            actual_hit_rate=performance.win_rate_pct
        )
        
        drift = self.drift_engine.calculate_drift(
            acc_30d=performance.win_rate_pct,
            acc_90d=performance.win_rate_pct - 2.0,
            acc_180d=performance.win_rate_pct - 1.0,
            acc_365d=performance.win_rate_pct + 1.0,
            all_time=performance.win_rate_pct
        )
        
        dept_perf = self.department_perf_engine.evaluate_department(
            department_id="macro_inflation",
            accuracy=performance.win_rate_pct + 5.0,
            stated_avg_confidence=88.0,
            bullish_ratio=55.0,
            bearish_ratio=45.0
        )
        
        regime_perf = self.regime_perf_engine.evaluate_regime(
            regime_name="Expansion",
            accuracy=performance.win_rate_pct,
            sample_size=42
        )
        
        strat_perf = self.strategy_perf_engine.evaluate_strategy(
            strategy_name="Long USD",
            predictions=self.active_predictions,
            accuracy=performance.win_rate_pct + 8.0,
            sample_size=15
        )
        
        scorecard = self.scorecard_engine.generate_scorecard(
            accuracy_pct=performance.win_rate_pct,
            calibration_pct=95.0,
            macro_score_pct=90.0,
            historical_pct=85.0,
            regime_pct=92.0,
            expectations_pct=88.0,
            quality_pct=91.0,
            timing_pct=84.0
        )
        
        report = self.reporting_engine.generate_report(
            scorecard=scorecard,
            performance=performance,
            calibration=calibration,
            drift=drift,
            department_rankings=[dept_perf],
            regime_performance=[regime_perf],
            strategy_performance=[strat_perf]
        )
        
        return report
