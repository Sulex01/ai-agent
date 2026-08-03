# Economic Calendar Intelligence Engine — Playbook

## Quickstart

```python
from core.intelligence.calendar import get_calendar_engine, EconomicEvent
from datetime import datetime, timezone, timedelta

engine = get_calendar_engine()

# Define upcoming events
events = [
    EconomicEvent(
        indicator="CPI",
        source_agency="BLS",
        scheduled_time=datetime.now(timezone.utc) + timedelta(days=3),
        forecast=3.1,
    ),
    EconomicEvent(
        indicator="NFP",
        source_agency="BLS",
        scheduled_time=datetime.now(timezone.utc) + timedelta(days=4),
        forecast=180_000,
    ),
    EconomicEvent(
        indicator="FOMC",
        source_agency="Federal Reserve",
        scheduled_time=datetime.now(timezone.utc) + timedelta(days=5),
    ),
]

# Generate full institutional calendar report
report = engine.generate_report(events, week_label="2026-W32")

print(report.dashboard.week_cluster.week_type)         # "High Volatility Week"
print(report.institutional_recommendation)              # Action summary
print(report.dashboard.total_critical)                  # Count of critical events
```

## Enriching a Single Event

```python
event = EconomicEvent(indicator="CPI", source_agency="BLS",
                      scheduled_time=datetime.now(timezone.utc), forecast=3.2)
cal = engine.enrich_event(event)

print(cal.importance.level)              # Critical
print(cal.risk.overall_risk)             # e.g. 87.5
print(cal.expectation.whisper_number)    # Institutional whisper vs consensus
print(len(cal.scenarios))               # 5 scenarios
print(cal.alerts[0].message)            # T-7D alert message
```

## Timeline Advancement

```python
from core.intelligence.calendar.timeline_engine import EventTimelineEngine
from core.intelligence.calendar.models import EventTimeline, EventTimelineStage
from datetime import datetime, timezone, timedelta
from uuid import uuid4

tl_engine = EventTimelineEngine()
raw = EventTimeline(
    event_id=uuid4(),
    indicator="CPI",
    current_stage=EventTimelineStage.T_MINUS_7D,
    scheduled_release=datetime.now(timezone.utc) + timedelta(days=7),
)
tl = tl_engine.initialize(raw)
tl = tl_engine.advance(tl.event_id)   # T-3D
tl = tl_engine.advance(tl.event_id)   # T-24H
print(tl.current_stage)               # EventTimelineStage.T_MINUS_24H
```

## Running Tests

```bash
python -m pytest tests/fios_core/intelligence/calendar/ -v
```
