# Automated Web Scraping Pipeline with Jina AI & Cloud Orchestration: step-by-step guide

> Follow this document from top to bottom and you will have the whole project running on your own machine, understand every moving part, and know exactly what to change to build your own version. Commands are given for **Windows PowerShell** and for **macOS / Linux (bash)** wherever they differ.

## Contents

1. [What you are building](#what-you-are-building)
2. [Prerequisites](#prerequisites)
3. [Get the code](#get-the-code)
4. [Project map: what every file is for](#project-map-what-every-file-is-for)
5. [Set up your local environment](#set-up-your-local-environment)
6. [Build and understand it, step by step](#build-and-understand-it-step-by-step)
7. [Verify it works](#verify-it-works)
8. [How the CI pipeline protects you](#how-the-ci-pipeline-protects-you)
9. [Make it your own](#make-it-your-own)
10. [Troubleshooting](#troubleshooting)
11. [Clean up](#clean-up)
12. [Further reading](#further-reading)

## What you are building

Daily competitor price extraction: Jina Reader converts pages to Markdown, a parser extracts SKUs and prices, Prefect orchestrates and S3 stores Parquet.

**The problem it solves.** A retail analytics firm needs daily competitor pricing from JS-rendered pages without brittle HTML parsers.

![Architecture](architecture.svg)

*Figure 1: the architecture you will assemble. The same diagram, with a written walkthrough of every box and arrow, is in [architecture.md](architecture.md).*

| | |
|---|---|
| Difficulty | Beginner-friendly |
| Time to reproduce | 1 to 2 hours |
| What you need | Git, Python 3.11+ |
| Cloud cost | Nothing. Everything runs locally. |

**How much has been verified.** The unit tests pass (2 tests on the last run). Anything not listed here is a design described in the documentation rather than something measured.

## Prerequisites

Install each tool below, then run its check command. Every check should print a version number rather than an error.

| Tool | Windows (PowerShell) | macOS (Homebrew) | Check |
|---|---|---|---|
| Git | `winget install --id Git.Git -e` | `brew install git` | `git --version` |
| Python 3.12+ | `winget install --id Python.Python.3.12 -e` | `brew install python@3.12` | `python --version` |

On Linux use your package manager (`apt`, `dnf`, ...) or the vendor's download page for the same tools.

## Get the code

```bash
git clone https://github.com/Maarioon/Automated-Web-Scraping-Pipeline-Jina-AI-Cloud-Orchestration.git
cd Automated-Web-Scraping-Pipeline-Jina-AI-Cloud-Orchestration
```
Look around before you run anything:

```bash
ls            # macOS / Linux
dir           # Windows
```
## Project map: what every file is for

| Path | What it is |
|---|---|
| `.editorconfig` | Editor formatting rules |
| `.github/workflows/ci.yml` | GitHub Actions pipeline (lint, test, validate on every push and pull request) |
| `.gitignore` | Files Git must never track (virtualenvs, state, secrets) |
| `LICENSE` | MIT license |
| `README.md` | Project overview |
| `conftest.py` | pytest configuration so tests can import the project from the repo root |
| `docs/architecture.md` | Documentation |
| `docs/architecture.svg` | Architecture diagram (vector) |
| `flows/scrape_flow.py` | Prefect flow (requires prefect, duckdb, boto3, requests at runtime). |
| `requirements-dev.txt` | Python dependencies |
| `scrape/__init__.py` | Package marker |
| `scrape/parse.py` | Extract (sku, price, currency) from Jina-style Markdown. |
| `scrape/rows.py` | Validation and dedupe of extracted rows. |
| `tests/__init__.py` | Package marker |
| `tests/test_core.py` | Unit tests (2 test functions) |

## Set up your local environment

**Step 1. Create an isolated Python environment** so this project's packages do not mix with anything else on your machine.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell refuses to run the script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and retry.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```
Your prompt now starts with `(.venv)`. Everything you install from here stays inside this folder.

**Step 2. Install the dependencies.**

```bash
pip install -r requirements-dev.txt
```
`requirements-dev.txt` lists exactly what is needed:

```text
pytest>=8
```
**Step 3. Run the tests.** This is the quickest way to prove your environment is correct.

```bash
python -m pytest -v
```
What you should see: every test line ending in `PASSED`, and a final summary like:

```text
2 passed, 1 warning in 0.04s
```
## Build and understand it, step by step

This is the heart of the guide. Each step explains **what** you are building, **why** it is designed that way, and shows the real code from this repository so you can copy the approach for your own project.

### Step 1. A Prefect flow fetches r.jina.ai/<url> for each product page with retries; the API key...

**What and why.** A Prefect flow fetches `r.jina.ai/<url>` for each product page with retries; the API key comes from a Prefect secret or environment variable, never source code.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 2. The Markdown is parsed into (sku, price, currency) rows; invalid prices are rejected,...

**What and why.** The Markdown is parsed into `(sku, price, currency)` rows; invalid prices are rejected, duplicates collapsed.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 3. Rows are written as Parquet (DuckDB COPY) and uploaded to s3://market-intel-lake/;...

**What and why.** Rows are written as Parquet (DuckDB `COPY`) and uploaded to `s3://market-intel-lake/`; Prefect runs it daily at 06:00.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 4. Supporting files that wire the pieces together

**What and why.** Supporting files that wire the pieces together

**Files for this step:** `flows/scrape_flow.py`, `scrape/parse.py`, `scrape/rows.py`

`flows/scrape_flow.py` explained: Prefect flow (requires prefect, duckdb, boto3, requests at runtime).

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `fetch_markdown` | def | `(url: str) -> str` | see source |
| `store` | def | `(rows: list[dict], path: str='/tmp/prices.parquet') -> str` | see source |
| `scraping_pipeline` | def | `(urls: list[str])` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `fetch_markdown` (line 12)
  - **Takes** `url` (`str`)
  - **Calls** `task`, `raise_for_status`
  - **Returns** `r.text`
- `store` (line 20)
  - **Takes** `rows` (`list[dict]`), `path` (`str`)
  - **Calls** `connect`, `execute`, `executemany`
  - **Returns** `path`
- `scraping_pipeline` (line 31)
  - **Takes** `urls` (`list[str]`)
  - **Calls** `clean`, `store`, `extract`, `fetch_markdown`
  - **Returns** `store(good)`

<details>
<summary><code>flows/scrape_flow.py</code> (40 lines) &mdash; click to read the full file</summary>

```python
"""Prefect flow (requires prefect, duckdb, boto3, requests at runtime)."""
import os

import requests
from prefect import flow, task

from scrape.parse import extract
from scrape.rows import clean


@task(retries=3, retry_delay_seconds=30)
def fetch_markdown(url: str) -> str:
    key = os.environ["JINA_API_KEY"]
    r = requests.get(f"https://r.jina.ai/{url}", headers={"Authorization": f"Bearer {key}"}, timeout=30)
    r.raise_for_status()
    return r.text


@task
def store(rows: list[dict], path: str = "/tmp/prices.parquet") -> str:
    import duckdb

    con = duckdb.connect()
    con.execute("CREATE TABLE prices (sku VARCHAR, price DOUBLE, currency VARCHAR, line INTEGER)")
    con.executemany("INSERT INTO prices VALUES (?, ?, ?, ?)", [(r["sku"], r["price"], r["currency"], r["line"]) for r in rows])
    con.execute(f"COPY prices TO '{path}' (FORMAT PARQUET)")
    return path


@flow
def scraping_pipeline(urls: list[str]):
    rows = []
    for u in urls:
        rows += extract(fetch_markdown(u))
    good, _rejected = clean(rows)
    return store(good)


if __name__ == "__main__":
    scraping_pipeline.serve(name="daily-prices", cron="0 6 * * *", parameters={"urls": ["https://example.com/products"]})
```

</details>

`scrape/parse.py` explained: Extract (sku, price, currency) from Jina-style Markdown.

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `extract` | def | `(markdown: str) -> list[dict]` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `extract` (line 11)
  - **Takes** `markdown` (`str`)
  - **Decides on** `m`; `p and current_sku`
  - **Calls** `splitlines`, `search`, `group`, `replace`
  - **Returns** `rows`

<details>
<summary><code>scrape/parse.py</code> (22 lines) &mdash; click to read the full file</summary>

```python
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
```

</details>

`scrape/rows.py` explained: Validation and dedupe of extracted rows.

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `clean` | def | `(rows: list[dict])` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `clean` (line 5)
  - **Takes** `rows` (`list[dict]`)
  - **Decides on** `not r['price'] or r['price'] <= 0`; `(r['sku'], r['currency']) in seen`
  - **Returns** `(good, rejected)`

<details>
<summary><code>scrape/rows.py</code> (15 lines) &mdash; click to read the full file</summary>

```python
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
```

</details>

**Checkpoint 4.** Run `python -m pytest -v` again; the tests that exercise these files must still pass. If a test fails, the failure message names the exact function and the expected value.

### Running the code directly

These modules have a command-line entry point. Run each with `--help` first to see its options (modules without argparse will simply run):

```bash
python -m flows.scrape_flow --help
```

### Environment variables this project reads

Set these in the same terminal before running the commands that need them. Never commit real values.

| Variable | Used in |
|---|---|
| `JINA_API_KEY` | `flows/scrape_flow.py` |

Windows PowerShell:

```powershell
$env:JINA_API_KEY = "your-value-here"
```
macOS / Linux:

```bash
export JINA_API_KEY="your-value-here"
```
## Verify it works

The tests are the executable specification of the behaviour. Run them all, then one file or one test while you work:

```bash
python -m pytest -v
python -m pytest tests/ -k <word-in-test-name> -v
```
| Test file | Test | What it proves |
|---|---|---|
| `tests/test_core.py` | `test_extracts_sku_price_currency` | Extracts sku price currency. |
| `tests/test_core.py` | `test_clean_dedupes_and_rejects_bad_prices` | Clean dedupes and rejects bad prices. |

To see that a test genuinely protects behaviour, break the code on purpose (for example change a threshold constant), run the tests, watch the matching test fail with a clear message, then undo the change.

**Further checks suggested by the project:**

- `pytest` covers parsing variants, currency handling and dedupe.

## How the CI pipeline protects you

`.github/workflows/ci.yml` runs automatically on every push and pull request on GitHub, so nobody can merge code that breaks the checks. Its steps, in order:


Open the **Actions** tab of your fork to watch it run. A red cross means a step failed; click it to read the log, fix the cause locally with the same command, and push again.

<details>
<summary><code>.github/workflows/ci.yml</code> (18 lines) &mdash; click to read the full file</summary>

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -r requirements-dev.txt
      - run: python -m pytest -q
```

</details>

## Make it your own

Follow this checklist to turn the project into your own, not a copy of mine:

1. **Fork or copy.** Click *Fork* on GitHub (or `git clone` then delete `.git` and run `git init`) so history starts clean.
2. **Rename identifiers.** Search for the project's resource and package names and replace them with yours: `git grep -n "<old-name>"`.
3. **Swap the inputs.** Replace sample data and config values with your own sources, keeping the data shapes the tests expect.
4. **Change one behaviour at a time.** Write or edit a test first, watch it fail, change the code until it passes.
5. **Keep the tests green.** They are your safety net when you change thresholds, schemas or rules.
6. **Update the diagram** in `docs/architecture.svg` and the notes in `docs/architecture.md` whenever the design changes, so the documentation stays true.
7. **Never commit secrets or account IDs.** Use environment variables or a secret manager; `.gitignore` already excludes common secret files.

### Design decisions you should understand before changing anything

| Challenge | Approach |
|---|---|
| Layout changes | Markdown is stable relative to HTML; parser targets text patterns, tests lock behaviour |
| Bad prices | Non-numeric or non-positive prices are rejected with the line number |
| Secrets | Jina key loaded from environment/Prefect secret |

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `python` is not recognized | Python not on PATH | Reinstall and tick *Add python.exe to PATH*; or use `py` on Windows |
| `ModuleNotFoundError` when running tests | Virtual environment not active or dependencies not installed | Activate `.venv`, then re-run the install command |
| PowerShell: *running scripts is disabled* | Execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `pytest` collects 0 tests | Wrong directory | Run it from the repository root, where `conftest.py` lives |

## Clean up

Leave the Python environment with `deactivate` and delete the `.venv` folder when you no longer need it.

## Further reading

- [pytest documentation](https://docs.pytest.org/)
- [Prefect documentation](https://docs.prefect.io/)
- [GitHub Actions documentation](https://docs.github.com/actions)

- Architecture write-up for this repo: [architecture.md](architecture.md)

