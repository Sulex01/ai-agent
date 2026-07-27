# Architecture Decision Records

## ADR-001: Modular Monorepo Structure

**Context:** FIOS requires multiple services, AI agents, and shared contracts per ACIB.

**Decision:** Adopt monorepo layout with `services/`, `ai/`, `shared/`, `apps/`, `infrastructure/`.

**Consequences:** Single repo for all components; legacy `tools/` retained during migration.

## ADR-002: FastAPI API Gateway

**Context:** Need versioned REST API with OpenAPI documentation.

**Decision:** Single FastAPI gateway exposing `/v1/` endpoints; services as Python modules initially.

**Consequences:** Faster MVP delivery; microservices can be extracted later.

## ADR-003: Explainability Over Signals

**Context:** Product identity prohibits signal-selling and trade execution advice.

**Decision:** Reframe signal/decision engines as market bias and scenario assessment.

**Consequences:** API and UI language aligns with FIOS North Star principles.
