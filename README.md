# Automated Web Scraping Pipeline with Jina AI & Cloud Orchestration

> **New here? Start with the [step-by-step guide](docs/STEP-BY-STEP.md)** and the **[hands-on walkthrough](docs/WALKTHROUGH.md).** The guide walks through prerequisites, setup, building each component, deploying, verifying, troubleshooting and adapting the project to your own.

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

Full detail, with Windows and macOS/Linux commands, expected output and troubleshooting, is in the [step-by-step guide](docs/STEP-BY-STEP.md). The short version:

1. Install Git and Python 3.11+ (add Docker Desktop and Terraform if the guide's prerequisites list them).
2. Clone and enter the repo: `git clone https://github.com/Maarioon/Automated-Web-Scraping-Pipeline-Jina-AI-Cloud-Orchestration.git` then `cd` into it.
3. Create and activate a virtual environment: `python -m venv .venv` then `.\.venv\Scripts\Activate.ps1` (Windows) or `source .venv/bin/activate` (macOS/Linux).
4. Install and test:

```bash
pip install -r requirements-dev.txt && python -m pytest
```

5. Continue with *Build and understand it, step by step* in the guide to run the stack, deploy and adapt it.

## How to prove it works

- `pytest` covers parsing variants, currency handling and dedupe.

## Layout

Every tracked file and what it is for (the step-by-step guide explains each one in depth):

| Path | What it is |
|---|---|
| `.github/workflows/ci.yml` | GitHub Actions pipeline (lint, test, validate on every push and pull request) |
| `README.md` | Project overview |
| `conftest.py` | pytest configuration so tests can import the project from the repo root |
| `docs/architecture.md` | Documentation |
| `flows/scrape_flow.py` | Prefect flow (requires prefect, duckdb, boto3, requests at runtime). |
| `requirements-dev.txt` | Python dependencies |
| `scrape/parse.py` | Extract (sku, price, currency) from Jina-style Markdown. |
| `scrape/rows.py` | Validation and dedupe of extracted rows. |
| `tests/test_core.py` | Unit tests (2 test functions) |

## License

MIT
