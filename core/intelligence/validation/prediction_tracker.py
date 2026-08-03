"""Prediction Tracker Engine — saves the decision state."""

from __future__ import annotations

import uuid
from core.intelligence.decision.models import InstitutionalDecision
from core.intelligence.validation.models import PredictionRecord
from core.intelligence.validation.prediction_version_engine import PredictionVersionEngine


class PredictionTrackerEngine:
    """Records the InstitutionalDecision into the validation database."""

    def __init__(self, version_engine: PredictionVersionEngine) -> None:
        self.version_engine = version_engine

    def track(self, decision: InstitutionalDecision) -> PredictionRecord:
        """Takes a live decision and stamps it into a PredictionRecord."""
        
        rec_id = f"PRED-{uuid.uuid4().hex[:8].upper()}"
        
        record = PredictionRecord(
            prediction_id=rec_id,
            version=1,
            bias=decision.executive_bias,
            target_asset=decision.bias_target,
            confidence=decision.confidence,
            conviction=decision.conviction.conviction_score,
            regime=decision.executive.regime if hasattr(decision.executive, 'regime') else "Unknown",
            expectation_state="Unknown", # Would be extracted from ExpectationReport
            execution_signal=decision.execution_signal.signal,
            time_horizon=decision.expected_holding_period,
            expected_move="N/A", # Will be quantified in future
            reasoning_summary=decision.executive.primary_driver,
            historical_analog=decision.executive.historical_analog,
        )
        
        self.version_engine.register_new(record)
        return record
