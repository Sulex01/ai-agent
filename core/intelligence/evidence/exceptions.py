"""Domain exceptions for the Evidence Engine."""


class EvidenceDomainError(Exception):
    """Base exception for all evidence domain errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class EvidenceValidationError(EvidenceDomainError):
    """Raised when evidence fails structural or semantic validation rules."""

    pass


class DuplicateEvidenceError(EvidenceDomainError):
    """Raised when evidence with an identical content hash already exists."""

    pass


class InvalidEvidenceTypeError(EvidenceDomainError):
    """Raised when an unsupported or inconsistent evidence type is supplied."""

    pass


class ExpiredEvidenceError(EvidenceDomainError):
    """Raised when evidence is no longer valid due to age or market relevance."""

    pass
