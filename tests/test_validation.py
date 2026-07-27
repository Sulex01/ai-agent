from shared.validation.data_validator import validate_api_payload


def test_validate_economic_release_ok():
    data = {
        "event_name": "CPI",
        "country": "US",
        "currency": "USD",
        "impact": "HIGH",
    }
    errors = validate_api_payload("economic_release", data)
    assert errors == []


def test_validate_economic_release_missing_field():
    errors = validate_api_payload("economic_release", {"event_name": "CPI"})
    assert len(errors) == 1


def test_validate_news_missing_title():
    errors = validate_api_payload("news_article", {"source": "Reuters"})
    assert "title" in errors[0]
