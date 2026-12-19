"""Validation and dedupe of extracted rows."""
from __future__ import annotations


def clean(rows: list[dict]):
    seen, good, rejected = set(), [], []
    for r in rows:
        if not r["price"] or r["price"] <= 0:
            rejected.append({**r, "reason": "non-positive price"})
        elif (r["sku"], r["currency"]) in seen:
            continue
        else:
            seen.add((r["sku"], r["currency"]))
            good.append(r)
    return good, rejected
