"""Normalization Engine — maps provider formats to canonical taxonomy."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class NormalizationEngine:
    """Maps provider-specific taxonomy into FIOS taxonomy."""

    def __init__(self) -> None:
        # Simplistic mapping for Sprint 18
        self._taxonomy = {
            "CPIAUCSL": "CPI",
            "PAYEMS": "NFP",
            "GDP": "GDP",
            "Consumer Price Index": "CPI",
        }

    def normalize_indicator_name(self, raw_name: str) -> str:
        """Returns the canonical FIOS name for an indicator."""
        return self._taxonomy.get(raw_name, raw_name)
