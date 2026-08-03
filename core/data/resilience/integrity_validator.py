"""Data integrity validation for incoming provider data (Sprint 22)."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Protocol, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar('T')

class ValidationError(Exception):
    """Raised when data fails validation."""
    pass


class ValidationRule(Protocol):
    """Protocol for data validation rules."""
    
    def validate(self, data: Any) -> bool:
        """Returns True if data is valid, False otherwise."""
        ...
        
    def get_error_message(self, data: Any) -> str:
        """Returns error message if validation fails."""
        ...


class NotNullRule:
    def __init__(self, field_path: List[str]):
        self.field_path = field_path
        
    def _get_value(self, data: Any) -> Any:
        current = data
        for field in self.field_path:
            if not isinstance(current, dict) or field not in current:
                return None
            current = current[field]
        return current

    def validate(self, data: Any) -> bool:
        return self._get_value(data) is not None

    def get_error_message(self, data: Any) -> str:
        return f"Required field '{'.'.join(self.field_path)}' is null or missing."


class ValueRangeRule:
    def __init__(self, field_path: List[str], min_val: Optional[float] = None, max_val: Optional[float] = None):
        self.field_path = field_path
        self.min_val = min_val
        self.max_val = max_val

    def _get_value(self, data: Any) -> Any:
        current = data
        for field in self.field_path:
            if not isinstance(current, dict) or field not in current:
                return None
            current = current[field]
        return current

    def validate(self, data: Any) -> bool:
        val = self._get_value(data)
        if val is None:
            return True # Not responsible for checking nulls
            
        try:
            float_val = float(val)
        except (ValueError, TypeError):
            return False

        if self.min_val is not None and float_val < self.min_val:
            return False
        if self.max_val is not None and float_val > self.max_val:
            return False
            
        return True

    def get_error_message(self, data: Any) -> str:
        val = self._get_value(data)
        return f"Value '{val}' for field '{'.'.join(self.field_path)}' is outside allowed range ({self.min_val}, {self.max_val})."


class IntegrityValidator:
    """Validates data using a set of rules."""

    def __init__(self):
        self._schemas: Dict[str, List[ValidationRule]] = {}

    def register_schema(self, schema_name: str, rules: List[ValidationRule]) -> None:
        """Registers a set of rules for a schema."""
        self._schemas[schema_name] = rules

    def validate(self, schema_name: str, data: Any) -> None:
        """
        Validates data against a registered schema.
        
        Raises:
            ValidationError: If data fails any validation rule.
        """
        if schema_name not in self._schemas:
            logger.warning(f"No validation schema registered for '{schema_name}'. Skipping validation.")
            return

        rules = self._schemas[schema_name]
        for rule in rules:
            if not rule.validate(data):
                error_msg = rule.get_error_message(data)
                logger.error(f"Data integrity validation failed for schema '{schema_name}': {error_msg}")
                raise ValidationError(error_msg)
                
        logger.debug(f"Data passed integrity validation for schema '{schema_name}'.")
