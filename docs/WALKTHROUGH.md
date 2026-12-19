# Hands-on walkthrough: a scheduled scraper that turns web pages into a clean price table

Many useful datasets are only available as web pages. This pipeline fetches a page as clean Markdown through the **Jina Reader** service, extracts SKU, price and currency with regular expressions, validates and de-duplicates the rows, stores them as Parquet with DuckDB, and runs every morning under **Prefect**. The extraction and cleaning logic (`scrape/parse.py`, `scrape/rows.py`) is plain Python with tests, so you can understand and change it without touching the network.

Time: about 75 minutes. Python 3.11+ for the logic. The flow needs `prefect`, `duckdb`, `requests` and a Jina API key.

> **Scrape responsibly.** Check each site's terms of service and `robots.txt`, rate-limit yourself, and only collect data you are allowed to collect. Use sites you own or that explicitly allow it while learning.

---

## Step 1. Tests

```powershell
git clone https://github.com/Maarioon/Automated-Web-Scraping-Pipeline-Jina-AI-Cloud-Orchestration.git
cd Automated-Web-Scraping-Pipeline-Jina-AI-Cloud-Orchestration
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -q
```

## Step 2. Extract from Markdown (`scrape/parse.py`)

`extract(markdown)` walks the text line by line:

1. A line matching `SKU` or `Item` followed by an identifier (3 to 20 letters, digits or dashes) sets the **current SKU**.
2. The next line containing a currency symbol and an amount (`$`, `€`, `£`; thousands commas and up to two decimals allowed) produces a row `{sku, price, currency, line}` and clears the current SKU.
3. Prices with no SKU before them are ignored.

Real run on a small sample page:

```text
# Shop
SKU: ABC-123
Price: $1,299.50
Item WID-9
Now €19.99 today
SKU GBP-1
Only £5
SKU: NOPRICE

SKU: ZERO-1
$0.00
SKU: ABC-123
$5
```

```text
{'sku': 'ABC-123', 'price': 1299.5, 'currency': 'USD', 'line': 3}
{'sku': 'WID-9',    'price': 19.99,  'currency': 'EUR', 'line': 5}
{'sku': 'GBP-1',    'price': 5.0,    'currency': 'GBP', 'line': 7}
{'sku': 'ZERO-1',   'price': 0.0,    'currency': 'USD', 'line': 11}
{'sku': 'ABC-123',  'price': 5.0,    'currency': 'USD', 'line': 13}
```

`NOPRICE` produced no row (it never got a price before the next SKU replaced it). The `line` number is kept so any value can be traced back to the exact line of the page. Regex extraction is brittle: it works because the site's layout is regular. When a site redesigns, rows silently change or vanish, so monitor row counts (exercise 3).

## Step 3. Clean and de-duplicate (`scrape/rows.py`)

`clean(rows)` returns `(good, rejected)`:

- a price that is zero or missing goes to **rejected** with reason `non-positive price`,
- a second row for the same `(sku, currency)` is **dropped** (first wins),
- everything else is kept.

On the five rows above:

```text
good:     ABC-123 USD 1299.50,  WID-9 EUR 19.99,  GBP-1 GBP 5.00        (3 rows)
rejected: [{'sku': 'ZERO-1', 'price': 0.0, ..., 'reason': 'non-positive price'}]
dropped silently: the second ABC-123 at $5 (same SKU and currency, first one wins)
```

That last behaviour deserves thought: the page listed two different prices for `ABC-123` (perhaps a sale price or a different variant), and the pipeline quietly keeps the first. Decide on purpose, and prefer to log or reject conflicting duplicates (exercise 2).

## Step 4. The Prefect flow (`flows/scrape_flow.py`)

- `fetch_markdown(url)` is a Prefect **task** with `retries=3` and a 30 s delay: it calls `https://r.jina.ai/<url>` with a `Bearer` token from the environment variable `JINA_API_KEY` and a 30 s timeout, and raises on HTTP errors so Prefect retries.
- `store(rows)` creates a DuckDB table and writes `/tmp/prices.parquet` (a Linux path; change it on Windows, for example `C:/temp/prices.parquet`).
- `scraping_pipeline(urls)` is the **flow**: fetch each URL, `extract`, `clean`, `store`.
- When run as a script it calls `.serve(name="daily-prices", cron="0 6 * * *", ...)`, so a Prefect worker process runs it every day at 06:00.

Note the `store` task builds its `COPY` statement by putting the path directly into SQL text; fine for a path you control, but never from user input.

Run it locally:

```powershell
pip install prefect duckdb requests pyarrow
$env:JINA_API_KEY = "<your key>"
python -c "from flows.scrape_flow import scraping_pipeline; print(scraping_pipeline(['https://example.com/products']))"
```

(Replace the URL with a page you may scrape; the sample URL in the file is a placeholder.) Inspect the result:

```powershell
python -c "import duckdb; print(duckdb.sql(\"select * from 'C:/temp/prices.parquet'\").df())"
```

For the cloud-orchestrated version, sign in to Prefect Cloud (`prefect cloud login`), then `python flows/scrape_flow.py` registers the deployment and you can watch runs, retries and logs in the UI.

## Exercises

1. Write the Parquet to S3 (`s3://bucket/prices/dt=<date>/`) instead of `/tmp`.
2. Make `clean` report conflicting duplicates in `rejected` with reason `conflicting price`.
3. Add a flow step that fails if fewer than 50 % of yesterday's row count was extracted (layout change detection).
4. Add a `scraped_at` timestamp and append daily snapshots to build a price history.
5. Add a test with a real saved Markdown page (store it under `tests/fixtures/`).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `KeyError: JINA_API_KEY` | Variable not set | Set it in the shell that runs the flow |
| 401 or 403 from the reader | Bad key, or the site blocks it | Check the key and the site's policy |
| Zero rows extracted | Page layout differs from the regexes | Print the Markdown and adjust `SKU` and `PRICE` |
| Windows path error writing Parquet | `/tmp` does not exist | Pass a valid `path` to `store` |
