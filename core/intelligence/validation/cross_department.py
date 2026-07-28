"""Cross Department Validator for Institutional Confidence Scaling."""

from typing import Any

from core.intelligence.analysis.result import SignalDirection


class CrossDepartmentValidator:
    """Validates the findings of a primary department against the broader FIOS intelligence suite."""

    @staticmethod
    def validate(
        primary_department_name: str,
        primary_regime: str,
        base_confidence: float,
        retail_sales_context: dict[str, Any] | None = None,
        gdp_context: dict[str, Any] | None = None,
        employment_context: dict[str, Any] | None = None,
        inflation_context: dict[str, Any] | None = None,
        central_bank_context: dict[str, Any] | None = None,
    ) -> tuple[float, list[str]]:
        """
        Adjusts the primary department's confidence based on macroeconomic confluence.
        Returns the adjusted confidence score and a list of conflict/confluence descriptions.
        """
        adjusted_confidence = base_confidence
        validation_notes = []

        # Example simplistic validation logic for Housing
        if primary_department_name == "Housing Department":
            if "Boom" in primary_regime or "Expansion" in primary_regime:
                if retail_sales_context and retail_sales_context.get("consumer_strength_score", 50) > 70:
                    adjusted_confidence += 5.0
                    validation_notes.append("Confluence: Housing Expansion validated by Strong Consumer.")
                elif retail_sales_context and retail_sales_context.get("consumer_strength_score", 50) < 40:
                    adjusted_confidence -= 15.0
                    validation_notes.append("Conflict: Housing Expansion contradicts Weak Consumer. Reducing confidence.")

                if employment_context and employment_context.get("employment_trend") == "STRONG":
                    adjusted_confidence += 5.0
                    validation_notes.append("Confluence: Housing Expansion validated by Strong Employment.")

            elif "Recession" in primary_regime or "Correction" in primary_regime:
                if retail_sales_context and retail_sales_context.get("consumer_strength_score", 50) < 40:
                    adjusted_confidence += 10.0
                    validation_notes.append("Confluence: Housing Recession validated by Weak Consumer.")
                if central_bank_context and central_bank_context.get("policy_bias") == "HAWKISH":
                    adjusted_confidence += 5.0
                    validation_notes.append("Confluence: Housing Correction validated by Hawkish Monetary Policy.")

        # Ensure confidence stays within bounds
        final_confidence = max(0.0, min(100.0, adjusted_confidence))
        return final_confidence, validation_notes
