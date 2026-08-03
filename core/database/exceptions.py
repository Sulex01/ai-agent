"""Database-specific exceptions for the Persistent Intelligence Database (PID).

These exceptions provide a clear, layered error hierarchy for diagnosing
failures at any level of the persistence stack.
"""

from __future__ import annotations


class PIDBaseException(Exception):
    """Base exception for all PID-related errors."""

    def __init__(self, message: str, cause: Exception | None = None) -> None:
        super().__init__(message)
        self.cause = cause
        self.message = message

    def __str__(self) -> str:
        if self.cause:
            return f"{self.message} — caused by: {self.cause!r}"
        return self.message


class DatabaseConnectionError(PIDBaseException):
    """Raised when the database connection cannot be established or is lost."""


class MigrationError(PIDBaseException):
    """Raised when an Alembic migration fails."""


class PersistenceError(PIDBaseException):
    """Raised when a record cannot be persisted to the database."""


class RepositoryError(PIDBaseException):
    """Raised when a repository operation fails (read, write, delete, search)."""


class TransactionError(PIDBaseException):
    """Raised when a transaction cannot be committed or rolled back."""


class OptimisticLockError(PIDBaseException):
    """Raised when an optimistic lock (version conflict) is detected."""


class RecordNotFoundError(RepositoryError):
    """Raised when a requested record does not exist in the database."""


class DuplicateRecordError(RepositoryError):
    """Raised when attempting to insert a record that already exists."""


class ValidationError(PIDBaseException):
    """Raised when a record fails integrity or business rule validation."""


class ArchiveError(PIDBaseException):
    """Raised when an archive or restore operation fails."""


class BackupError(PIDBaseException):
    """Raised when a backup operation fails."""


class CacheError(PIDBaseException):
    """Raised when a cache read or write fails."""


class SearchError(PIDBaseException):
    """Raised when a search query fails to execute."""


class VersioningError(PIDBaseException):
    """Raised when a versioning or time-travel operation fails."""


class AuditError(PIDBaseException):
    """Raised when an audit trail write fails."""


class EventStoreError(PIDBaseException):
    """Raised when writing to or reading from the event store fails."""
