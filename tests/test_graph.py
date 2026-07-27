from tools.intelligence_graph import IntelligenceGraph


def test_export_empty_graph():
    graph = IntelligenceGraph()
    exported = graph.export()
    assert "nodes" in exported
    assert "links" in exported
    assert exported["nodes"] == []
    assert exported["links"] == []


def test_add_node_and_edge():
    graph = IntelligenceGraph()
    graph.add_node("USD", node_type="currency", weight=1.5)
    graph.add_edge("USD", "EURUSD", "strengthens", 0.8)
    exported = graph.export()
    assert len(exported["nodes"]) == 2
    assert len(exported["links"]) == 1
    assert exported["links"][0]["source"] == "USD"
