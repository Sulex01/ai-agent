"""Intelligent Recovery Engine — CTO Upgrade 10."""

from __future__ import annotations

import logging
from core.data.collector import IntelligentDataCollector
from core.data.models import CanonicalMarketData

logger = logging.getLogger(__name__)


class RecoveryEngine:
    """Ensures the pipeline never stops if one provider is unavailable."""

    def __init__(self, collector: IntelligentDataCollector) -> None:
        self.collector = collector
        
        # Fallback chains for Sprint 18
        self._fallbacks = {
            "FRED": ["TradingEconomics", "BLS"],
            "BLS": ["FRED", "TradingEconomics"],
        }

    def fetch_with_recovery(self, indicator: str, primary_provider: str) -> CanonicalMarketData | None:
        # Try primary
        data = self.collector.collect(indicator, primary_provider)
        if data is not None:
            return data
            
        logger.warning(f"Primary provider {primary_provider} failed for {indicator}. Initiating recovery...")
        
        # Try fallbacks
        fallbacks = self._fallbacks.get(primary_provider, [])
        for fallback in fallbacks:
            logger.info(f"Attempting fallback provider {fallback} for {indicator}...")
            data = self.collector.collect(indicator, fallback)
            if data is not None:
                logger.info(f"Recovered {indicator} using {fallback}.")
                return data
                
        logger.error(f"All recovery options exhausted for {indicator}.")
        return None
