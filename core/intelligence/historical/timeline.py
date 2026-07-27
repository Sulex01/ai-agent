"""Timeline Engine.

Produces a chronological comparison explaining similarities and differences
across the top historical analogs.
"""

from __future__ import annotations

from .models import HistoricalAnalog, TimelineSummary


class TimelineEngine:
    """Generates the chronological timeline summary."""

    def generate_timeline(self, analogs: list[HistoricalAnalog]) -> TimelineSummary:
        """Create a narrative spanning the top matches ordered chronologically."""
        if not analogs:
            return TimelineSummary(narrative="No historical analogs found.", events_in_order=[])

        # Sort chronologically (oldest first)
        chronological_analogs = sorted(analogs, key=lambda a: a.event.date)
        
        events_in_order = []
        narrative_parts = []
        
        for analog in chronological_analogs:
            date_str = analog.event.date.strftime("%b %Y")
            events_in_order.append(f"{date_str}: {analog.event.name}")
            
            # Highlight key lesson and any major divergence
            part = f"In {date_str}, {analog.event.lesson.what_happened} "
            if analog.divergences:
                div = analog.divergences[0]
                part += f"However, unlike today, {div.factor} was {div.historical_value}. "
            part += f"The key lesson was that {analog.event.lesson.key_takeaway.lower()}"
            
            narrative_parts.append(part)
            
        narrative = " ".join(narrative_parts)

        return TimelineSummary(
            narrative=narrative,
            events_in_order=events_in_order
        )
