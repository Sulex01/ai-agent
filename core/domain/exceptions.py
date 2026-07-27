"""Typed exception hierarchy for the FIOS Financial Domain (Ontology).

All exceptions derive from :class:`DomainError` so callers can catch the
base class or be specific about the failure mode.
"""

from __future__ import annotations


class DomainError(Exception):
    """Base exception for all financial domain errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __repr__(self) -> str:  # pragma: no cover
        return f"{self.__class__.__name__}(message={self.message!r})"


class UnknownCurrencyError(DomainError):
    """Raised when an ISO currency code cannot be resolved."""

    def __init__(self, code: str) -> None:
        super().__init__(f"Unknown currency code: {code!r}")
        self.code = code


class UnknownCountryError(DomainError):
    """Raised when a country code or name cannot be resolved."""

    def __init__(self, identifier: str) -> None:
        super().__init__(f"Unknown country identifier: {identifier!r}")
        self.identifier = identifier


class UnknownCentralBankError(DomainError):
    """Raised when a central bank identifier cannot be resolved."""

    def __init__(self, identifier: str) -> None:
        super().__init__(f"Unknown central bank: {identifier!r}")
        self.identifier = identifier


class UnknownIndicatorError(DomainError):
    """Raised when an economic indicator code cannot be resolved."""

    def __init__(self, code: str) -> None:
        super().__init__(f"Unknown economic indicator: {code!r}")
        self.code = code


class UnknownAssetError(DomainError):
    """Raised when an asset ticker or identifier cannot be resolved."""

    def __init__(self, identifier: str) -> None:
        super().__init__(f"Unknown asset: {identifier!r}")
        self.identifier = identifier


class InvalidRelationshipError(DomainError):
    """Raised when an asset relationship is structurally invalid."""

    def __init__(self, source: str, target: str, reason: str) -> None:
        super().__init__(
            f"Invalid relationship {source!r} → {target!r}: {reason}"
        )
        self.source = source
        self.target = target
        self.reason = reason


class DomainValidationError(DomainError):
    """Raised when a domain model fails business-rule validation."""

    def __init__(self, model: str, field: str, reason: str) -> None:
        super().__init__(f"{model}.{field}: {reason}")
        self.model = model
        self.field = field
        self.reason = reason
