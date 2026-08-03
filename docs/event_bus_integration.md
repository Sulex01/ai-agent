# Event Bus Integration Guide

## Pub/Sub Event Binding

`EventBridge` subscribes to topic strings on `InternalEventBus`:

- `ReleaseEvent`: Micro data ingestion and validation releases.
- `InstitutionalDecision`: Primary decision output from Executive Decision Engine.
- `MarketExpectationReport`: Pre-release pricing & positioning models.
- `MarketRegimeReport`: Macro regime classification.
- `CrossAssetReport`: Multi-asset transmission chains and risk scores.
- `ValidationReport`: Accuracy & PnL scorecard updates.
- `AlertEvent`: Escalated risk events requiring immediate trader attention.
