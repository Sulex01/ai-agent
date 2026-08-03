"""Currency Engine — institutional G10 & CNH foreign exchange intelligence."""

from __future__ import annotations

from core.intelligence.cross_asset.models import CurrencyState


class CurrencyEngine:
    """Evaluates currency biases, safe haven dynamics, carry trades, and commodity FX linkages."""

    def evaluate(self, executive_bias: str, regime: str) -> CurrencyState:
        bias_lower = executive_bias.lower()
        regime_lower = regime.lower()

        if "inflation" in regime_lower or "hawkish" in bias_lower:
            usd = "Strong Bullish"
            eur = "Bearish"
            gbp = "Neutral to Bearish"
            jpy = "Weak / Funding Squeeze"
            chf = "Strong Bullish (Safe Haven)"
            cad = "Bullish (Oil linkage)"
            aud = "Bearish"
            nzd = "Bearish"
            cnh = "Bearish"
            safe_haven = "USD & CHF"
            carry = "USD"
            funding = "JPY & EUR"
            growth = "AUD & NZD"
            commodity_curr = "CAD & NOK"
        elif "expansion" in regime_lower or "bullish" in bias_lower:
            usd = "Bearish"
            eur = "Bullish"
            gbp = "Bullish"
            jpy = "Bearish"
            chf = "Neutral"
            cad = "Bullish"
            aud = "Strong Bullish"
            nzd = "Bullish"
            cnh = "Bullish"
            safe_haven = "CHF"
            carry = "AUD & NZD"
            funding = "JPY & USD"
            growth = "AUD, EUR & NZD"
            commodity_curr = "AUD, CAD & NOK"
        else:
            usd = "Bullish (Flight to Safety)"
            eur = "Bearish"
            gbp = "Bearish"
            jpy = "Strong Bullish (Unwind)"
            chf = "Strong Bullish"
            cad = "Bearish"
            aud = "Bearish"
            nzd = "Bearish"
            cnh = "Bearish"
            safe_haven = "JPY, CHF & USD"
            carry = "None (Unwind Active)"
            funding = "USD"
            growth = "AUD & NZD"
            commodity_curr = "CAD & AUD"

        return CurrencyState(
            usd_bias=usd,
            eur_bias=eur,
            gbp_bias=gbp,
            jpy_bias=jpy,
            chf_bias=chf,
            cad_bias=cad,
            aud_bias=aud,
            nzd_bias=nzd,
            cnh_bias=cnh,
            safe_haven_currency=safe_haven,
            carry_currency=carry,
            funding_currency=funding,
            growth_currency=growth,
            commodity_currency=commodity_curr,
        )
