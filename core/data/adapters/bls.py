"""BLS Data Adapter (Live Integration)."""

from __future__ import annotations

import os
import uuid
import logging
import requests
import json
from datetime import datetime, timezone
from typing import Dict, Any

from core.data.adapters.base import BaseDataAdapter
from core.data.models import CanonicalMarketData, ProviderHealth, DataMetadata
from core.data.resilience import RateLimiter, RetryHandler

logger = logging.getLogger(__name__)


class BlsAdapter(BaseDataAdapter):
    """Adapter for the Bureau of Labor Statistics (BLS) API."""

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.environ.get("BLS_API_KEY", "")
        self.base_url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
        self.session = requests.Session()
        
        # BLS allows 500 requests per day with registration, which is ~0.005 per second.
        # But we'll limit to 1 per second bursts.
        self.rate_limiter = RateLimiter(rate_per_sec=1.0)
        self.retry_handler = RetryHandler(max_retries=3, base_delay_sec=1.5)

    def connect(self) -> None:
        pass

    def _do_fetch(self, indicator: str, **kwargs: Any) -> Dict[str, Any]:
        self.rate_limiter.wait()
        
        headers = {'Content-type': 'application/json'}
        data = json.dumps({
            "seriesid": [indicator],
            "registrationkey": self.api_key,
        })
        
        start_time = datetime.now(timezone.utc)
        response = self.session.post(self.base_url, data=data, headers=headers, timeout=10.0)
        latency_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
        
        response.raise_for_status()
        res_data = response.json()
        
        return {
            "raw": res_data,
            "latency_ms": latency_ms
        }

    def fetch(self, indicator: str, **kwargs: Any) -> Dict[str, Any]:
        return self.retry_handler.execute(self._do_fetch, indicator, **kwargs)

    def normalize(self, raw_data: Dict[str, Any]) -> CanonicalMarketData:
        try:
            data = raw_data.get("raw", {})
            latency_ms = raw_data.get("latency_ms", 0.0)
            
            if data.get("status") != "REQUEST_SUCCEEDED":
                raise ValueError(f"BLS API returned failed status: {data.get('message')}")
                
            series_data = data["Results"]["series"][0]["data"]
            if not series_data:
                raise ValueError("No data available in BLS response.")
                
            latest = series_data[0]
            value = float(latest["value"])
            year = latest["year"]
            periodName = latest["periodName"]
            
            try:
                date_obj = datetime.strptime(f"{year}-{periodName}-01", "%Y-%B-%d").replace(tzinfo=timezone.utc)
            except ValueError:
                date_obj = datetime.now(timezone.utc)
                
            metadata = DataMetadata(
                provider="BLS",
                version=1,
                received_time=datetime.now(timezone.utc),
                release_time=date_obj,
                confidence=95.0,
                latency_ms=latency_ms,
                checksum="none",
                quality_score=95.0,
            )
            
            return CanonicalMarketData(
                id=uuid.uuid4(),
                indicator="BLS_Series",
                asset=None,
                source="BLS",
                actual=value,
                release_time=date_obj,
                quality_score=95.0,
                confidence=95.0,
                metadata=metadata
            )
        except Exception as e:
            logger.error(f"Error normalizing BLS data: {e}")
            raise

    def validate(self, data: CanonicalMarketData) -> bool:
        if not data.actual and data.actual != 0.0:
            return False
        return True

    def health_check(self) -> ProviderHealth:
        return ProviderHealth(
            provider_name="BLS",
            status="Online" if self.api_key else "Degraded",
            latency_ms=0.0
        )

    def disconnect(self) -> None:
        if hasattr(self, "session"):
            self.session.close()
