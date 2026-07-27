from shared.events.event_bus import emit_event, get_recent_events, subscribe


def test_emit_and_retrieve_event():
    received = []

    def handler(event):
        received.append(event)

    subscribe("TestEvent", handler)
    event = emit_event("TestEvent", "test-service", {"key": "value"})
    assert event["eventType"] == "TestEvent"
    assert event["producer"] == "test-service"
    assert len(received) == 1
    assert get_recent_events(1)[0]["eventId"] == event["eventId"]
