"""Analysis department registry with full dependency injection support.

The :class:`AnalysisRegistry` is the single source of truth for which
departments participate in any given analysis execution.  It is designed
to be:

- **Injectable** — constructed explicitly, never a global singleton.
- **Validated** — departments must pass a structural check on registration.
- **Duplicate-safe** — registering the same ``department_id`` twice raises
  :class:`~core.intelligence.analysis.exceptions.DuplicateDepartmentError`.
- **Lazy-initialisation friendly** — departments can be registered at any
  point before the first :meth:`~core.intelligence.analysis.executor.AnalysisExecutor`
  execution call.

Usage::

    registry = AnalysisRegistry()
    registry.register(MacroAnalysisDepartment())
    registry.register(CentralBankAnalysisDepartment())
    registry.register(CorrelationAnalysisDepartment())

    executor = AnalysisExecutor(registry=registry)
"""

from __future__ import annotations

import logging

from core.intelligence.analysis.base import BaseAnalysisDepartment, DepartmentMetadata
from core.intelligence.analysis.exceptions import (
    DepartmentNotFoundError,
    DepartmentValidationError,
    DuplicateDepartmentError,
)

logger = logging.getLogger(__name__)


class AnalysisRegistry:
    """Injectable, validated registry of :class:`BaseAnalysisDepartment` instances.

    The registry holds a mapping of ``department_id → department`` and
    enforces the following invariants:

    1. No two departments share the same ``department_id``.
    2. Every registered department passes :meth:`_validate`.
    3. No global state — each registry instance is fully independent.

    Thread Safety
    -------------
    This registry does **not** use locks.  It is designed for a single-writer
    (application startup / dependency injection) and multiple-reader
    (concurrent executor) access pattern.  In production, register all
    departments during bootstrap before any request processing begins.
    """

    def __init__(self) -> None:
        self._departments: dict[str, BaseAnalysisDepartment] = {}

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def register(self, department: BaseAnalysisDepartment) -> None:
        """Register a department.

        Parameters
        ----------
        department:
            A concrete :class:`BaseAnalysisDepartment` instance.

        Raises
        ------
        DuplicateDepartmentError
            If a department with the same ``department_id`` is already registered.
        DepartmentValidationError
            If the department fails structural validation.
        """
        self._validate(department)
        dept_id = department.department_id
        if dept_id in self._departments:
            raise DuplicateDepartmentError(dept_id)
        self._departments[dept_id] = department
        logger.info(
            "Registered analysis department: %s (weight=%.2f)",
            department.department_name,
            department.department_weight,
        )

    def unregister(self, department_id: str) -> None:
        """Remove a department from the registry.

        Parameters
        ----------
        department_id:
            The ``department_id`` of the department to remove.

        Raises
        ------
        DepartmentNotFoundError
            If no department with that ID exists.
        """
        if department_id not in self._departments:
            raise DepartmentNotFoundError(department_id)
        removed = self._departments.pop(department_id)
        logger.info("Unregistered analysis department: %s", removed.department_name)

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def get(self, department_id: str) -> BaseAnalysisDepartment:
        """Return a department by its ID.

        Raises
        ------
        DepartmentNotFoundError
            If no department with that ID exists.
        """
        if department_id not in self._departments:
            raise DepartmentNotFoundError(department_id)
        return self._departments[department_id]

    def list_all(self) -> list[BaseAnalysisDepartment]:
        """Return all registered departments as an ordered list.

        The order reflects insertion order (Python 3.7+ dict guarantee).
        """
        return list(self._departments.values())

    def list_ids(self) -> list[str]:
        """Return all registered department IDs."""
        return list(self._departments.keys())

    def list_metadata(self) -> list[DepartmentMetadata]:
        """Return metadata for all registered departments."""
        return [dept.get_metadata() for dept in self._departments.values()]

    def is_registered(self, department_id: str) -> bool:
        """Return True if a department with this ID is registered."""
        return department_id in self._departments

    def count(self) -> int:
        """Return the number of registered departments."""
        return len(self._departments)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    @staticmethod
    def _validate(department: BaseAnalysisDepartment) -> None:
        """Validate a department before registration.

        Raises
        ------
        DepartmentValidationError
            On any structural problem.
        """
        dept_id = department.department_id

        if not isinstance(department, BaseAnalysisDepartment):
            raise DepartmentValidationError(
                dept_id or "unknown",
                "Department must be a subclass of BaseAnalysisDepartment.",
            )

        if not dept_id or not dept_id.strip():
            raise DepartmentValidationError(
                "unknown",
                "department_id must be a non-empty string.",
            )

        if not department.department_name or not department.department_name.strip():
            raise DepartmentValidationError(
                dept_id,
                "department_name must be a non-empty string.",
            )

        weight = department.department_weight
        if not (0.0 <= weight <= 1.0):
            raise DepartmentValidationError(
                dept_id,
                f"department_weight must be in [0.0, 1.0], got {weight}.",
            )

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return self.count()

    def __contains__(self, department_id: str) -> bool:
        return self.is_registered(department_id)

    def __repr__(self) -> str:  # pragma: no cover
        ids = ", ".join(self.list_ids()) or "empty"
        return f"AnalysisRegistry(departments=[{ids}])"
