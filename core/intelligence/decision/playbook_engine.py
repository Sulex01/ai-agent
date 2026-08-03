"""Macro Playbook Engine — provides institutional playbook for current regime."""

from __future__ import annotations

from core.intelligence.decision.models import MacroPlaybookEntry


class PlaybookEngine:
    """Generates the institutional playbook based on the current regime."""

    @staticmethod
    def get_playbook(regime: str) -> MacroPlaybookEntry:
        # Simplified hardcoded playbooks for Sprint 16
        if regime in ["Expansion", "Late Expansion"]:
            return MacroPlaybookEntry(
                regime=regime,
                historical_behavior=["Fed hikes", "USD rises", "Gold weakens", "Tech underperforms", "Financials outperform"],
                average_duration="8-14 months",
                typical_winners=["Financials", "Energy", "Value", "USD"],
                typical_losers=["Tech Growth", "Long Duration", "Gold"],
                key_risks=["Inflation reacceleration", "Policy error (over-tightening)"],
                institutional_guidance="Favor cyclicals and value over growth. Keep duration short.",
            )
        elif regime in ["Slowdown", "Contraction"]:
            return MacroPlaybookEntry(
                regime=regime,
                historical_behavior=["Fed cuts", "USD weakens", "Gold strengthens", "Growth outperforms"],
                average_duration="6-12 months",
                typical_winners=["Treasuries", "Gold", "Defensives", "Tech"],
                typical_losers=["Cyclicals", "High Yield Credit", "Energy"],
                key_risks=["Credit event", "Liquidity shock"],
                institutional_guidance="Increase duration. Favor quality and defensives. Reduce equity beta.",
            )
        else: # Recovery
            return MacroPlaybookEntry(
                regime=regime,
                historical_behavior=["Fed on hold or easing", "USD mixed", "Equities rally across board"],
                average_duration="12-24 months",
                typical_winners=["Small Caps", "Tech", "Cyclicals", "Credit"],
                typical_losers=["Cash", "Defensives", "Treasuries"],
                key_risks=["Premature tightening", "Inflation bounce"],
                institutional_guidance="Maximum risk budget. Favor high-beta and small caps.",
            )
