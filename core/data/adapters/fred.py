"""FRED Data Adapter (Live Integration)."""

from __future__ import annotations

import os
import uuid
import logging
import requests
from datetime import datetime, timezone
from typing import Dict, Any

from core.data.adapters.base import BaseDataAdapter
from core.data.models import CanonicalMarketData, ProviderHealth, DataMetadata
from core.data.resilience import RateLimiter, RetryHandler

logger = logging.getLogger(__name__)


class FredAdapter(BaseDataAdapter):
    """Adapter for the Federal Reserve Economic Data (FRED) API."""

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.environ.get("FRED_API_KEY", "")
        self.base_url = "https://api.stlouisfed.org/fred"
        self.session = requests.Session()
        # FRED API limit is 120 requests per minute (2 per second)
        self.rate_limiter = RateLimiter(rate_per_sec=2.0)
        self.retry_handler = RetryHandler(max_retries=3, base_delay_sec=1.0)
        
        if not self.api_key:
            logger.warning("FRED_API_KEY not found in environment. FRED adapter will operate in degraded mode or fail.")

    def connect(self) -> None:
        pass

    def _do_fetch(self, indicator: str, **kwargs: Any) -> Dict[str, Any]:
        self.rate_limiter.wait()
        
        if not self.api_key:
            raise ValueError("FRED_API_KEY is not configured.")
            
        endpoint = f"{self.base_url}/series/observations"
        params = {
            "series_id": indicator,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": "desc",
            "limit": 1
        }
        
        params.update(kwargs)
        
        start_time = datetime.now(timezone.utc)
        response = self.session.get(endpoint, params=params, timeout=10.0)
        latency_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
        
        response.raise_for_status()
        data = response.json()
        
        return {
            "raw": data,
            "latency_ms": latency_ms
        }

    def fetch(self, indicator: str, **kwargs: Any) -> Dict[str, Any]:
        return self.retry_handler.execute(self._do_fetch, indicator, **kwargs)

    def normalize(self, raw_data: Dict[str, Any]) -> CanonicalMarketData:
        try:
            latency_ms = raw_data.get("latency_ms", 0.0)
            data = raw_data.get("raw", {})
            
            observations = data.get("observations", [])
            if not observations:
                raise ValueError("No observations returned from FRED.")
                
            obs = observations[0]
            val_str = obs.get("value", ".")
            if val_str == ".":
                value = 0.0 
            else:
                value = float(val_str)
                
            date_str = obs.get("date", "")
            release_time = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            
            metadata = DataMetadata(
                provider="FRED",
                version=1,
                received_time=datetime.now(timezone.utc),
                release_time=release_time,
                confidence=95.0,
                latency_ms=latency_ms,
                checksum="none",
                quality_score=95.0,
            )
            
            return CanonicalMarketData(
                id=uuid.uuid4(),
                indicator="FRED_Series",
                asset=None,
                source="FRED",
                actual=value,
                release_time=release_time,
                quality_score=95.0,
                confidence=95.0,
                metadata=metadata
            )
        except Exception as e:
            logger.error(f"Error normalizing FRED data: {e}")
            raise

    def validate(self, data: CanonicalMarketData) -> bool:
        if not data.actual and data.actual != 0.0:
            return False
        return True

    def health_check(self) -> ProviderHealth:
        status = "Online" if self.api_key else "Degraded (No API Key)"
        latency = 0.0
        
        if self.api_key:
            try:
                res = self.fetch("GDP", limit=1)
                latency = res.get("latency_ms", 0.0)
            except Exception:
                status = "Offline"
                
        return ProviderHealth(
            provider_name="FRED",
            status=status,
            latency_ms=latency
        )

    def disconnect(self) -> None:
        if hasattr(self, "session"):
            self.session.close()
