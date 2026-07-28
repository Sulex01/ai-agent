"""Specialist macro departments."""

from .central_bank import CentralBankDepartment
from .consumer_confidence import ConsumerConfidenceDepartment
from .employment import EmploymentDepartment
from .gdp import GDPDepartment
from .housing import HousingDepartment
from .inflation import InflationDepartment
from .manufacturing import ManufacturingDepartment
from .pmi import PMIDepartment
from .retail_sales import RetailSalesDepartment
from .trade_balance import TradeBalanceDepartment

__all__ = [
    "CentralBankDepartment",
    "ConsumerConfidenceDepartment",
    "EmploymentDepartment",
    "GDPDepartment",
    "HousingDepartment",
    "InflationDepartment",
    "ManufacturingDepartment",
    "PMIDepartment",
    "RetailSalesDepartment",
    "TradeBalanceDepartment",
]
