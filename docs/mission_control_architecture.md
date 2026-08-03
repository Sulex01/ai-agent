# Mission Control Platform — Architecture Guide

## Overview

The **Mission Control Platform** serves as FIOS's institutional command center and operating system interface.
It is **strictly non-analytical**: it performs zero market reasoning and consumes outputs produced by downstream intelligence engines.

```
InternalEventBus → EventBridge → StateEngine & AlertCenter → DashboardEngine → MissionControlSnapshot → Backend API / UI
```

## Core Design Principles

1. **Deterministic State Aggregation**: Caches raw intelligence reports and dynamically builds immutable Pydantic v2 `MissionControlSnapshot` instances.
2. **Event-Driven Pub/Sub**: Subscribes directly to `InternalEventBus` for release events, decisions, and regime reports.
3. **Multi-Dashboard Command Center**: Serves 10 specialized dashboard modules (Executive, Macro, Expectations, Regime, CrossAsset, Decision, Calendar, Validation, Portfolio, Research).
4. **Historical Market Replay**: Integrates a `MarketReplayEngine` capable of streaming historical event sequences (e.g., 2008 Lehman crisis, 2022 Inflation shock).
