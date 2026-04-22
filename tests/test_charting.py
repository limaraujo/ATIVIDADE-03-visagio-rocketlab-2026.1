from app.charting import suggest_chart_from_rows


def test_suggest_chart_prefers_categorical_x_and_numeric_y() -> None:
    rows = [
        {"estado": "SP", "ticket_medio_brl": 100.5},
        {"estado": "RJ", "ticket_medio_brl": 200.0},
    ]
    spec = suggest_chart_from_rows(["estado", "ticket_medio_brl"], rows)
    assert spec is not None
    assert spec.x == "estado"
    assert spec.y == "ticket_medio_brl"
    assert spec.chart_type == "bar"
