# Automated Web Scraping Pipeline with Jina AI & Cloud Orchestration

Daily competitor price extraction: Jina Reader converts pages to Markdown, a parser extracts SKUs and prices, Prefect orchestrates and S3 stores Parquet.

![Architecture](docs/architecture.svg)

## Problem

A retail analytics firm needs daily competitor pricing from JS-rendered pages without brittle HTML parsers.

## Architecture

- A Prefect flow fetches `r.jina.ai/<url>` for each product page with retries; the API key comes from a Prefect secret or environment variable, never source code.
- The Markdown is parsed into `(sku, price, currency)` rows; invalid prices are rejected, duplicates collapsed.
- Rows are written as Parquet (DuckDB `COPY`) and uploaded to `s3://market-intel-lake/`; Prefect runs it daily at 06:00.

| Component | Role |
|---|---|
| `scrape/parse.py` | Markdown price/SKU extraction |
| `scrape/rows.py` | Validation and dedupe |
| `flows/scrape_flow.py` | Prefect flow with DuckDB Parquet export |

## Operational challenges and how this design handles them

| Challenge | Approach |
|---|---|
| Layout changes | Markdown is stable relative to HTML; parser targets text patterns, tests lock behaviour |
| Bad prices | Non-numeric or non-positive prices are rejected with the line number |
| Secrets | Jina key loaded from environment/Prefect secret |

## Getting started

```bash
pip install -r requirements-dev.txt && python -m pytest
```

## How to prove it works

- `pytest` covers parsing variants, currency handling and dedupe.

## Layout

```
src dirs   scrape
other       flows
tests/      unit tests
```

## License

MIT
