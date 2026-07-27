"""Department adapter package — bridges legacy AI agents to the analysis framework."""

from core.intelligence.analysis.departments.central_bank_department import (
    CentralBankAnalysisDepartment,
)
from core.intelligence.analysis.departments.correlation_department import (
    CorrelationAnalysisDepartment,
)
from core.intelligence.analysis.departments.macro_department import (
    MacroAnalysisDepartment,
)

__all__ = [
    "MacroAnalysisDepartment",
    "CentralBankAnalysisDepartment",
    "CorrelationAnalysisDepartment",
]
