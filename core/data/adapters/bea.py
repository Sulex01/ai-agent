"""BEA Data Adapter (Live Integration)."""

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


class BeaAdapter(BaseDataAdapter):
    """Adapter for the Bureau of Economic Analysis (BEA) API."""

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.environ.get("BEA_API_KEY", "")
        self.base_url = "https://apps.bea.gov/api/data"
        self.session = requests.Session()
        
        # BEA allows 100 requests per minute
        self.rate_limiter = RateLimiter(rate_per_sec=1.5)
        self.retry_handler = RetryHandler(max_retries=3, base_delay_sec=1.0)

    def connect(self) -> None:
        pass

    def _do_fetch(self, indicator: str, **kwargs: Any) -> Dict[str, Any]:
        self.rate_limiter.wait()
        
        params = {
            "UserID": self.api_key,
            "method": "GetData",
            "datasetname": "NIPA",
            "TableName": indicator,
            "Frequency": "Q",
            "Year": "ALL",
            "ResultFormat": "JSON"
        }
        params.update(kwargs)
        
        start_time = datetime.now(timezone.utc)
        response = self.session.get(self.base_url, params=params, timeout=15.0)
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
            
            beaapi = data.get("BEAAPI", {})
            results = beaapi.get("Results", {})
            data_list = results.get("Data", [])
            
            if not data_list:
                raise ValueError("No data returned from BEA.")
                
            latest = data_list[-1]
            value = float(latest.get("DataValue", 0.0))
            
            date_obj = datetime.now(timezone.utc)
                
            metadata = DataMetadata(
                provider="BEA",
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
                indicator="BEA_Series",
                asset=None,
                source="BEA",
                actual=value,
                release_time=date_obj,
                quality_score=95.0,
                confidence=95.0,
                metadata=metadata
            )
        except Exception as e:
            logger.error(f"Error normalizing BEA data: {e}")
            raise

    def validate(self, data: CanonicalMarketData) -> bool:
        if not data.actual and data.actual != 0.0:
            return False
        return True

    def health_check(self) -> ProviderHealth:
        return ProviderHealth(
            provider_name="BEA",
            status="Online" if self.api_key else "Degraded",
            latency_ms=0.0
        )

    def disconnect(self) -> None:
        if hasattr(self, "session"):
            self.session.close()
