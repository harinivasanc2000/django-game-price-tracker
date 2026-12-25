"""
CeX console price collector for daily time-series training data.

Public Algolia endpoint (no login):
  POST https://search.webuy.io/1/indexes/*/queries
  index: prod_cex_uk

Usage (notebook or script):
  from cex_collect import collect_and_save
  df = collect_and_save()
"""

from __future__ import annotations

import os
import time
import uuid
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd
import requests

CEX_API = "https://search.webuy.io/1/indexes/*/queries"
CEX_CSV = "cex_products.csv"

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
}

COLUMN_ORDER = [
    "box_id",
    "title",
    "sell_price",
    "previous_price",
    "cash_price",
    "exchange_price",
    "category",
    "super_category",
    "rating",
    "in_stock_online",
    "url",
    "search_term",
    "scrape_date",
    "scraped_at",
    "run_id",
]

CONSOLE_TERMS = [
    "ps4 console",
    "ps5 console",
    "xbox one console",
    "xbox series console",
    "nintendo switch console",
    "steam deck",
]


def search_cex(term: str, page: int = 0, hits_per_page: int = 100) -> Optional[dict]:
    """POST to CeX Algolia. Returns JSON dict or None."""
    payload = {
        "requests": [
            {
                "indexName": "prod_cex_uk",
                "params": f"query={term}&hitsPerPage={hits_per_page}&page={page}",
            }
        ]
    }
    try:
        r = requests.post(CEX_API, headers=HEADERS, json=payload, timeout=12)
        print(f"  [cex] term={term!r} page={page} status={r.status_code}")
        if r.status_code != 200:
            print(f"  body preview: {r.text[:300]}")
            return None
        return r.json()
    except Exception as e:
        print(f"  [cex] error: {e}")
        return None


def extract_product(hit: dict) -> dict:
    """Map one Algolia hit -> flat training row."""
    box_id = hit.get("boxId") or hit.get("objectID")
    return {
        "box_id": box_id,
        "title": hit.get("boxName"),
        "sell_price": hit.get("sellPrice"),
        "previous_price": hit.get("previousPrice"),
        "cash_price": hit.get("cashPriceCalculated"),
        "exchange_price": hit.get("exchangePriceCalculated"),
        "category": hit.get("categoryFriendlyName"),
        "super_category": hit.get("superCatFriendlyName"),
        "rating": hit.get("rating"),
        "in_stock_online": bool(hit.get("inStockOnline")),
        "url": f"https://uk.webuy.com/product-detail?id={box_id}" if box_id else None,
    }


def is_console(product: dict) -> bool:
    cat = (product.get("category") or "").lower()
    return "console" in cat


def stamp_run(products: list, run_id: str = None) -> list:
    """Add scrape_date, scraped_at, run_id to every product from this run."""
    now = datetime.now()
    scraped_at = now.isoformat(timespec="seconds")
    scrape_date = now.date().isoformat()
    run_id = run_id or str(uuid.uuid4())[:8]
    for p in products:
        p["scraped_at"] = scraped_at
        p["scrape_date"] = scrape_date
        p["run_id"] = run_id
    return products


def collect_cex_consoles(
    terms: List[str] = None,
    max_pages: int = 3,
    hits_per_page: int = 100,
) -> List[dict]:
    """Paginate terms, keep console-category rows, dedupe box_id within this run."""
    terms = terms or CONSOLE_TERMS
    all_rows: List[dict] = []
    seen_ids = set()

    for term in terms:
        print(f"\n=== CeX searching: {term} ===")
        for page in range(max_pages):
            data = search_cex(term, page=page, hits_per_page=hits_per_page)
            if not data:
                break
            hits = (data.get("results") or [{}])[0].get("hits") or []
            if not hits:
                print("  no more hits")
                break

            products = [extract_product(h) for h in hits]
            consoles = [p for p in products if is_console(p)]
            print(f"  page {page}: {len(hits)} hits -> {len(consoles)} consoles")

            for p in consoles:
                bid = p.get("box_id")
                if bid and bid in seen_ids:
                    continue
                if bid:
                    seen_ids.add(bid)
                p["search_term"] = term
                all_rows.append(p)

            time.sleep(1.0)

    print(f"\nCeX unique consoles this run: {len(all_rows)}")
    return all_rows


def append_plain(df: pd.DataFrame, path: str = CEX_CSV) -> None:
    """Always append; full run history."""
    if os.path.exists(path):
        df.to_csv(path, mode="a", header=False, index=False, encoding="utf-8")
        print(f"Appended {len(df)} rows -> {path}")
    else:
        df.to_csv(path, index=False, encoding="utf-8")
        print(f"Created {path} with {len(df)} rows")


def append_deduped(new_df: pd.DataFrame, path: str = CEX_CSV) -> pd.DataFrame:
    """
    Merge with existing CSV; keep one row per (box_id, scrape_date)
    with the latest scraped_at. Recommended for daily model training.
    """
    if os.path.exists(path):
        old = pd.read_csv(path)
        combined = pd.concat([old, new_df], ignore_index=True)
    else:
        combined = new_df.copy()

    if "scraped_at" in combined.columns:
        combined = combined.sort_values("scraped_at")
    combined = combined.drop_duplicates(subset=["box_id", "scrape_date"], keep="last")

    ordered = [c for c in COLUMN_ORDER if c in combined.columns]
    rest = [c for c in combined.columns if c not in ordered]
    combined = combined.reindex(columns=ordered + rest)
    combined.to_csv(path, index=False, encoding="utf-8")
    print(f"Saved {len(combined)} unique (box_id, scrape_date) rows -> {path}")
    return combined


def load_history(path: str = CEX_CSV) -> pd.DataFrame:
    if not os.path.exists(path):
        print(f"No file yet: {path}")
        return pd.DataFrame()
    df = pd.read_csv(path)
    dates = sorted(df["scrape_date"].unique()) if "scrape_date" in df.columns else []
    print(
        f"Loaded {len(df)} rows | {df['box_id'].nunique()} products | dates: {dates}"
    )
    return df


def price_changes(df: pd.DataFrame) -> pd.DataFrame:
    """Rows where sell_price changed vs previous scrape for the same box_id."""
    if df.empty:
        return df
    d = df.sort_values(["box_id", "scrape_date", "scraped_at"]).copy()
    d["price_delta"] = d.groupby("box_id")["sell_price"].diff()
    changed = d[d["price_delta"].notna() & (d["price_delta"] != 0)]
    cols = ["box_id", "title", "scrape_date", "sell_price", "price_delta", "in_stock_online"]
    return changed[[c for c in cols if c in changed.columns]]


def collect_and_save(
    terms: List[str] = None,
    max_pages: int = 3,
    path: str = CEX_CSV,
    dedupe: bool = True,
) -> pd.DataFrame:
    """
    Full pipeline: collect consoles -> stamp run -> save history.
    dedupe=True keeps one row per (box_id, scrape_date).
    """
    products = collect_cex_consoles(terms=terms, max_pages=max_pages)
    products = stamp_run(products)
    df = pd.DataFrame(products)
    if df.empty:
        print("No products collected")
        return df

    cols = [c for c in COLUMN_ORDER if c in df.columns]
    extra = [c for c in df.columns if c not in cols]
    df = df.reindex(columns=cols + extra)

    print(f"Run date : {df['scrape_date'].iloc[0]}")
    print(f"Run time : {df['scraped_at'].iloc[0]}")
    print(f"Run id   : {df['run_id'].iloc[0]}")
    print(f"Rows     : {len(df)}")
    print(f"Unique box_ids: {df['box_id'].nunique()}")

    if dedupe:
        return append_deduped(df, path)
    append_plain(df, path)
    return df


if __name__ == "__main__":
    hist = collect_and_save()
    if not hist.empty:
        print("\nRows per scrape_date:")
        print(hist.groupby("scrape_date").size())
        ch = price_changes(hist)
        print(f"\nPrice-change events: {len(ch)}")
        if len(ch):
            print(ch.head(20).to_string(index=False))
