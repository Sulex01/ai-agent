"""Prediction Versioning Engine — tracks changes to predictions without overwriting."""

from __future__ import annotations

from core.intelligence.validation.models import PredictionRecord, PredictionVersionHistory
from core.intelligence.validation.exceptions import PredictionNotFoundError


class PredictionVersionEngine:
    """Never overwrites predictions. Manages versions of a single prediction."""

    def __init__(self) -> None:
        self._store: dict[str, PredictionVersionHistory] = {}

    def register_new(self, record: PredictionRecord) -> None:
        """Registers a net-new prediction."""
        self._store[record.prediction_id] = PredictionVersionHistory(
            prediction_id=record.prediction_id,
            original_prediction=record,
        )

    def revise(self, prediction_id: str, new_record: PredictionRecord, reason: str) -> None:
        """Appends a revision."""
        if prediction_id not in self._store:
            raise PredictionNotFoundError(f"Cannot revise unknown prediction {prediction_id}")
            
        history = self._store[prediction_id]
        
        # Pydantic v2 immutability handling (using model_copy)
        updated_revisions = list(history.revisions) + [new_record]
        updated_reasons = list(history.reason_for_changes) + [reason]
        
        self._store[prediction_id] = history.model_copy(update={
            "revisions": updated_revisions,
            "reason_for_changes": updated_reasons,
        })

    def get_history(self, prediction_id: str) -> PredictionVersionHistory:
        if prediction_id not in self._store:
            raise PredictionNotFoundError(f"Prediction {prediction_id} not found.")
        return self._store[prediction_id]
