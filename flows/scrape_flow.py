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
