"""Data Lineage Engine — CTO Upgrade 7."""

from __future__ import annotations

from core.data.models import DataLineage
import uuid


class LineageEngine:
    """Tracks the full lifecycle of a data point from source to consumer."""

    def __init__(self) -> None:
        self._lineage_records: dict[uuid.UUID, DataLineage] = {}

    def record_creation(self, data_id: uuid.UUID, sources: list[str]) -> None:
        self._lineage_records[data_id] = DataLineage(
            data_id=data_id,
            sources=sources,
            processing_steps=["Collected"],
            consumers=[]
        )

    def record_step(self, data_id: uuid.UUID, step_name: str) -> None:
        if data_id in self._lineage_records:
            # Pydantic v2 immutability handling
            current = self._lineage_records[data_id]
            updated_steps = list(current.processing_steps) + [step_name]
            self._lineage_records[data_id] = current.model_copy(update={"processing_steps": updated_steps})

    def record_consumption(self, data_id: uuid.UUID, consumer_name: str) -> None:
        if data_id in self._lineage_records:
            current = self._lineage_records[data_id]
            if consumer_name not in current.consumers:
                updated_consumers = list(current.consumers) + [consumer_name]
                self._lineage_records[data_id] = current.model_copy(update={"consumers": updated_consumers})
