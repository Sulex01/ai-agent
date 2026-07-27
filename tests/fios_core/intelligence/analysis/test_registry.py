"""Tests for AnalysisRegistry — registration, validation, duplicate prevention."""

from __future__ import annotations

import pytest

from core.intelligence.analysis.base import BaseAnalysisDepartment
from core.intelligence.analysis.exceptions import (
    DepartmentNotFoundError,
    DepartmentValidationError,
    DuplicateDepartmentError,
)
from core.intelligence.analysis.registry import AnalysisRegistry
from core.intelligence.analysis.result import DepartmentDecision, SignalDirection
from core.intelligence.context.models import IntelligenceContext


# ---------------------------------------------------------------------------
# Fixtures: stub departments
# ---------------------------------------------------------------------------


class _StubDepartment(BaseAnalysisDepartment):
    """Minimal concrete department for testing."""

    def __init__(self, dept_id: str = "stub_v1", weight: float = 0.80) -> None:
        self._id = dept_id
        self._weight = weight

    @property
    def department_id(self) -> str:
        return self._id

    @property
    def department_name(self) -> str:
        return f"Stub Department ({self._id})"

    @property
    def department_weight(self) -> float:
        return self._weight

    async def analyze(self, context: IntelligenceContext) -> DepartmentDecision:
        return DepartmentDecision(
            department_id=self.department_id,
            department_name=self.department_name,
            department_weight=self.department_weight,
            market_bias=SignalDirection.NEUTRAL,
            confidence=70.0,
            priority=50,
        )


class _BadWeightDepartment(_StubDepartment):
    @property
    def department_weight(self) -> float:
        return 1.5  # out of range


class _EmptyIdDepartment(_StubDepartment):
    @property
    def department_id(self) -> str:
        return ""  # invalid


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def test_register_single_department():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    assert registry.count() == 1
    assert "macro_v1" in registry


def test_register_multiple_departments():
    registry = AnalysisRegistry()
    for dept_id in ("macro_v1", "central_bank_v1", "correlation_v1"):
        registry.register(_StubDepartment(dept_id))
    assert registry.count() == 3
    assert registry.list_ids() == ["macro_v1", "central_bank_v1", "correlation_v1"]


def test_duplicate_registration_raises():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    with pytest.raises(DuplicateDepartmentError) as exc_info:
        registry.register(_StubDepartment("macro_v1"))
    assert "macro_v1" in str(exc_info.value)


# ---------------------------------------------------------------------------
# Unregistration
# ---------------------------------------------------------------------------


def test_unregister_existing_department():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    registry.unregister("macro_v1")
    assert registry.count() == 0
    assert "macro_v1" not in registry


def test_unregister_nonexistent_raises():
    registry = AnalysisRegistry()
    with pytest.raises(DepartmentNotFoundError):
        registry.unregister("nonexistent_v1")


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------


def test_get_existing_department():
    registry = AnalysisRegistry()
    dept = _StubDepartment("macro_v1")
    registry.register(dept)
    retrieved = registry.get("macro_v1")
    assert retrieved is dept


def test_get_missing_department_raises():
    registry = AnalysisRegistry()
    with pytest.raises(DepartmentNotFoundError):
        registry.get("nonexistent_v1")


def test_list_all_returns_all_departments():
    registry = AnalysisRegistry()
    depts = [_StubDepartment(f"dept_{i}") for i in range(3)]
    for d in depts:
        registry.register(d)
    result = registry.list_all()
    assert len(result) == 3
    assert all(d in result for d in depts)


def test_list_metadata():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1", weight=0.95))
    metadata = registry.list_metadata()
    assert len(metadata) == 1
    assert metadata[0].department_id == "macro_v1"
    assert metadata[0].department_weight == 0.95


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def test_invalid_weight_raises_on_registration():
    registry = AnalysisRegistry()
    with pytest.raises(DepartmentValidationError) as exc_info:
        registry.register(_BadWeightDepartment())
    assert "weight" in str(exc_info.value).lower()


def test_empty_department_id_raises_on_registration():
    registry = AnalysisRegistry()
    with pytest.raises(DepartmentValidationError):
        registry.register(_EmptyIdDepartment())


# ---------------------------------------------------------------------------
# Isolation: each registry is independent
# ---------------------------------------------------------------------------


def test_registries_are_independent():
    r1 = AnalysisRegistry()
    r2 = AnalysisRegistry()
    r1.register(_StubDepartment("macro_v1"))
    assert "macro_v1" not in r2


# ---------------------------------------------------------------------------
# Dunder / interface
# ---------------------------------------------------------------------------


def test_len_returns_count():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("a"))
    registry.register(_StubDepartment("b"))
    assert len(registry) == 2


def test_contains_operator():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    assert "macro_v1" in registry
    assert "unknown" not in registry


def test_is_registered():
    registry = AnalysisRegistry()
    registry.register(_StubDepartment("macro_v1"))
    assert registry.is_registered("macro_v1") is True
    assert registry.is_registered("other") is False
