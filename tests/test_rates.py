from server.rates import filter_rows, search_rows, sort_rows

ROWS = [
    {"code": "USD", "name": "US Dollar", "rate": 1.0},
    {"code": "RWF", "name": "Rwandan Franc", "rate": 1400.0},
    {"code": "KES", "name": "Kenyan Shilling", "rate": 129.0},
]


def test_filter_africa():
    result = filter_rows(ROWS, "africa")
    assert [r["code"] for r in result] == ["RWF", "KES"]


def test_search_by_name():
    assert search_rows(ROWS, "kenyan")[0]["code"] == "KES"


def test_sort_rate_high():
    assert sort_rows(ROWS, "rate_high")[0]["code"] == "RWF"