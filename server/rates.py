MAJOR = ["USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "CNY"]
AFRICA = ["RWF", "KES", "UGX", "TZS", "BIF", "ETB", "NGN", "GHS",
          "ZAR", "EGP", "MAD", "XOF", "XAF", "CDF", "ZMW", "MWK"]


def build_rows(rates, names):
    return [{"code": c, "name": names.get(c, ""), "rate": r}
            for c, r in rates.items()]


def filter_rows(rows, filter_by):
    if filter_by == "major":
        return [r for r in rows if r["code"] in MAJOR]
    if filter_by == "africa":
        return [r for r in rows if r["code"] in AFRICA]
    return rows


def search_rows(rows, text):
    text = text.strip().lower()
    if not text:
        return rows
    return [r for r in rows
            if text in r["code"].lower() or text in r["name"].lower()]


def sort_rows(rows, sort_by):
    if sort_by == "name":
        return sorted(rows, key=lambda r: r["name"])
    if sort_by == "rate_low":
        return sorted(rows, key=lambda r: r["rate"])
    if sort_by == "rate_high":
        return sorted(rows, key=lambda r: r["rate"], reverse=True)
    return sorted(rows, key=lambda r: r["code"])