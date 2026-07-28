"""Internal registry for the Macro Intelligence Engine's specialist departments."""

from __future__ import annotations

from core.intelligence.analysis.registry import AnalysisRegistry


def register_macro_departments() -> AnalysisRegistry:
    """Instantiate and register all internal macro specialists.
    
    This registry is PRIVATE to the Macro Intelligence Engine. These
    departments are never exposed directly to the Institutional Decision Engine.
    """
    registry = AnalysisRegistry()

    # Import departments locally to avoid circular dependencies
    from .departments.central_bank import CentralBankDepartment
    from .departments.consumer_confidence import ConsumerConfidenceDepartment
    from .departments.employment import EmploymentDepartment
    from .departments.gdp import GDPDepartment
    from .departments.housing import HousingDepartment
    from .departments.inflation import InflationDepartment
    from .departments.manufacturing import ManufacturingDepartment
    from .departments.pmi import PMIDepartment
    from .departments.retail_sales import RetailSalesDepartment
    from .departments.trade_balance import TradeBalanceDepartment

    # Register all internal specialists
    registry.register(CentralBankDepartment())
    registry.register(ConsumerConfidenceDepartment())
    registry.register(EmploymentDepartment())
    registry.register(GDPDepartment())
    registry.register(HousingDepartment())
    registry.register(InflationDepartment())
    registry.register(ManufacturingDepartment())
    registry.register(PMIDepartment())
    registry.register(RetailSalesDepartment())
    registry.register(TradeBalanceDepartment())

    return registry
