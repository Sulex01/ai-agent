"""Typed exception hierarchy for the Institutional Analysis Framework.

All exceptions in this module derive from :class:`AnalysisFrameworkError`
so callers can catch the base class or be specific about failure modes.
"""

from __future__ import annotations


class AnalysisFrameworkError(Exception):
    """Base exception for all analysis framework errors."""

    def __init__(self, message: str, *, department_id: str | None = None) -> None:
        super().__init__(message)
        self.department_id = department_id
        self.message = message

    def __repr__(self) -> str:  # pragma: no cover
        parts = [f"message={self.message!r}"]
        if self.department_id:
            parts.append(f"department_id={self.department_id!r}")
        return f"{self.__class__.__name__}({', '.join(parts)})"


class DuplicateDepartmentError(AnalysisFrameworkError):
    """Raised when a department with the same ID is registered twice."""

    def __init__(self, department_id: str) -> None:
        super().__init__(
            f"Department '{department_id}' is already registered. "
            "Unregister it first before re-registering.",
            department_id=department_id,
        )


class DepartmentNotFoundError(AnalysisFrameworkError):
    """Raised when a requested department ID does not exist in the registry."""

    def __init__(self, department_id: str) -> None:
        super().__init__(
            f"Department '{department_id}' was not found in the registry.",
            department_id=department_id,
        )


class AnalysisTimeoutError(AnalysisFrameworkError):
    """Raised when a department exceeds its allocated execution time budget."""

    def __init__(self, department_id: str, timeout_seconds: float) -> None:
        super().__init__(
            f"Department '{department_id}' exceeded its timeout of {timeout_seconds}s.",
            department_id=department_id,
        )
        self.timeout_seconds = timeout_seconds


class AnalysisExecutionError(AnalysisFrameworkError):
    """Raised when a department raises an unexpected error during analysis."""

    def __init__(self, department_id: str, cause: BaseException) -> None:
        super().__init__(
            f"Department '{department_id}' raised an error during execution: {cause}",
            department_id=department_id,
        )
        self.cause = cause


class DepartmentValidationError(AnalysisFrameworkError):
    """Raised when a department fails structural validation on registration."""

    def __init__(self, department_id: str, reason: str) -> None:
        super().__init__(
            f"Department '{department_id}' failed validation: {reason}",
            department_id=department_id,
        )
        self.reason = reason
