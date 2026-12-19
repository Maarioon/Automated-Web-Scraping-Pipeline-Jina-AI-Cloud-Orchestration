from scrape.parse import extract
from scrape.rows import clean

MD = """# Widgets
SKU: AB-102
Price: $1,249.99 (was $1,399)

Item #XY-7
Now only €49.90

SKU: ZZ-1
Call for price
"""


def test_extracts_sku_price_currency():
    rows = extract(MD)
    assert [(r["sku"], r["price"], r["currency"]) for r in rows] == [("AB-102", 1249.99, "USD"), ("XY-7", 49.9, "EUR")]


def test_clean_dedupes_and_rejects_bad_prices():
    rows = [{"sku": "A", "price": 5.0, "currency": "USD"}, {"sku": "A", "price": 6.0, "currency": "USD"},
            {"sku": "B", "price": 0, "currency": "USD"}]
    good, bad = clean(rows)
    assert [r["price"] for r in good] == [5.0] and bad[0]["reason"] == "non-positive price"
