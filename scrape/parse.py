"""Extract (sku, price, currency) from Jina-style Markdown."""
from __future__ import annotations

import re

SKU = re.compile(r"\b(?:SKU|Item)[:#\s-]*([A-Z0-9-]{3,20})\b")
PRICE = re.compile(r"(?P<cur>[$€£])\s?(?P<amt>\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)")
SYMBOLS = {"$": "USD", "€": "EUR", "£": "GBP"}


def extract(markdown: str) -> list[dict]:
    rows, current_sku = [], None
    for n, line in enumerate(markdown.splitlines(), 1):
        m = SKU.search(line)
        if m:
            current_sku = m.group(1)
        p = PRICE.search(line)
        if p and current_sku:
            rows.append({"sku": current_sku, "price": float(p.group("amt").replace(",", "")),
                         "currency": SYMBOLS[p.group("cur")], "line": n})
            current_sku = None
    return rows
