from core.intelligence.regime.memory import RegimeMemoryEngine


def test_regime_memory_engine_initialization():
    memory = RegimeMemoryEngine.process_memory("Late Expansion")

    assert memory.previous_regime == "Late Expansion"
    assert memory.regime_duration_days == 90
    assert memory.consecutive_days_in_regime == 30
    assert len(memory.transition_history) > 0


def test_regime_memory_engine_update():
    initial = RegimeMemoryEngine.process_memory("Expansion")
    updated = RegimeMemoryEngine.process_memory("Slowdown", previous_memory=initial)

    assert updated.previous_regime == "Expansion"
    assert updated.consecutive_days_in_regime == 1
    assert "Expansion -> Slowdown" in updated.transition_history[-1]
