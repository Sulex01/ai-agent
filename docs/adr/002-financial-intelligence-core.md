# ADR-002: Financial Intelligence Core

## Context

FIOS requires AI departments to consume processed intelligence — never raw API data. The prototype used flat `tools/` modules with dict-based contracts.

## Decision

Introduce `core/intelligence/` with six engines:

- `evidence/` — extraction, verification, source reliability
- `context/` — typed context assembly for departments
- `confidence/` — explainable confidence scoring
- `memory/` — institutional memory wrapper
- `knowledge/` — knowledge graph snapshots
- `reasoning/` — causal chain and CIO synthesis
- `pipeline/` — canonical data flow orchestrator

The CIO (`services/ai_orchestrator/cio.py`) delegates to `IntelligencePipeline`.

## Consequences

- AI departments receive `IntelligenceContext.to_prompt_block()` only
- All service contracts use Pydantic models
- Legacy `tools/` retained during migration
- Tests live under `tests/fios_core/` (not `tests/core/`) to avoid package shadowing
