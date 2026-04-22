from app.postprocessing import paginate_rows, sort_rows


def test_sort_rows_desc_by_numeric_column() -> None:
    rows = [{"categoria": "A", "total": 2}, {"categoria": "B", "total": 5}]
    sorted_rows = sort_rows(rows)
    assert sorted_rows[0]["total"] == 5


def test_paginate_rows_limits_output() -> None:
    rows = [{"i": i} for i in range(10)]
    page = paginate_rows(rows, limit=3, offset=2)
    assert [item["i"] for item in page] == [2, 3, 4]
