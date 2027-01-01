# Django Game Price Tracker

A UK-first Django app for finding public game prices, comparing stores, viewing price history, and tracking drops. It covers PC, PS4, PS5, Xbox, Switch, UK physical retailers, used-game shops, and clearly labelled marketplace/keyshop links.

This is a comparison tool, not a store. Prices can change or be blocked by a retailer, so confirm the edition, platform, region, condition, delivery cost, and final price on the seller's page.

| Doc | Purpose |
|-----|---------|
| **[CHANGELOG.md](CHANGELOG.md)** | Newest-first implementation notes (always prepend; never overwrite) |
| **[DEVELOPER.md](DEVELOPER.md)** | File map, request flows, extension contracts, tests |
| **[SOURCES.md](SOURCES.md)** | Retailer / API policy and soft-fail behaviour |
| **[Data Science Price Tracker/](Data%20Science%20Price%20Tracker/)** | Offline CeX console snapshots for ML / time-series training |

---

## Quick start

```bash
git clone https://github.com/harinivasanc2000/django-game-price-tracker.git
cd django-game-price-tracker
chmod +x run.sh
./run.sh
```

`run.sh` creates `.venv` when needed, installs missing dependencies, applies migrations, seeds optional reference prices, and starts Django. Open <http://127.0.0.1:8000/>.

For manual setup:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py test
python manage.py runserver
```

Copy `.env.example` to `.env` if you want local overrides. Redis/Celery is optional; `python manage.py refresh_prices` records a compact cross-platform snapshot without it. To run the automatic 12-hour schedule, start a Redis server and a worker/beat process:

```bash
celery -A config worker --beat --loglevel=INFO --concurrency=2
```

---

## Main pages

| URL | Purpose |
|---|---|
| `/` | Dynamic PC/PS4/PS5/Xbox/Switch UK deal feeds (`?platform=ps4` works without JavaScript) |
| `/api/home-deals/?platform=ps4` | Cached, server-escaped HTML fragment used by the home platform selector |
| `/search/` | Cross-platform results plus 32 encoded UK/direct store links |
| `/steam/<app_id>/` | Live multi-store comparison, filters, graph, and tracking |
| `/guide/` | Public deal feeds and buying guidance |
| `/deals/` | Lowest current tracked offers plus public deals |
| `/history/` | Recent searches, views, and tracking actions |
| `/library/` | Private PS4 purchase checklist, spend summary, and owned-aware UK deal shortlist |
| `/signup/` | Create a local account for private libraries, watches, and alerts |
| `/research/` | Offline-analysis notes and training-data export |
| `/settings/` | Themes and wallpapers stored in the browser |
| `/export/tracked.json` | Current per-store offers for tracked games |
| `/export/training.csv` | Historical price snapshots for offline analysis |
| `/export/game/<slug>/prices.csv` | Bounded streaming history for one tracked game |

---

## Search and UK coverage

Search fans out across official digital storefronts first (Steam, PSN, Xbox, Nintendo), then UK physical / used sources. Unofficial or blocked endpoints **soft-fail**: the UI keeps a public search URL so the pipeline never hard-crashes on one retailer.

Typical UK sources include CeX, MusicMagpie, eBay UK, GAME, Argos, Currys, Smyths, and specialist shops. Detail panels prefer **official → physical → third-party**. See [SOURCES.md](SOURCES.md) for the full policy.

---

## Data Science Price Tracker (CeX daily snapshots)

Offline companion under [`Data Science Price Tracker/`](Data%20Science%20Price%20Tracker/) for collecting **structured console prices** from CeX and building day-over-day history for model training. This path is separate from the live Django request cycle so experiments do not slow the web app.

### Files

| Path | Role |
|------|------|
| [`cex_collect.py`](Data%20Science%20Price%20Tracker/cex_collect.py) | Collector module: Algolia search, console filter, stamp, save, price deltas |
| [`Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb) | Self-contained daily notebook (search → stamp → CSV → price delta). Run this |
| [`cex_products.csv`](Data%20Science%20Price%20Tracker/cex_products.csv) | Append-safe history (one row per product per day when using dedupe) |

### Design (time-series friendly)

- **Public API only** for CeX: `POST https://search.webuy.io/1/indexes/*/queries` (index `prod_cex_uk`) — no login, no credentials.
- Every run stamps rows with:
  - `scrape_date` — calendar day (`YYYY-MM-DD`) for daily grouping
  - `scraped_at` — full ISO timestamp of the run
  - `run_id` — short id shared by all rows from that run
- Stable product key: **`box_id`**
- **`append_deduped`** keeps one row per `(box_id, scrape_date)` (recommended for training)
- **`price_changes()`** computes day-over-day `sell_price` deltas for QA and features

### Quick run

```bash
cd "Data Science Price Tracker"
# open Webscrapping.ipynb and run all cells (once per day)
# optional module, not required by the notebook:
python cex_collect.py
```

The notebook is the source of truth for collection. `cex_collect.py` remains as a reusable module if you want the same flow from a script.

### Training columns

| Column | Source | Why keep it |
|--------|--------|-------------|
| `box_id` | CeX `boxId` | Unique product key |
| `title` | `boxName` | Display / text features |
| `sell_price` | `sellPrice` | Primary price signal |
| `previous_price` | `previousPrice` | CeX “was £X” signal |
| `cash_price` | `cashPriceCalculated` | Trade-in cash |
| `exchange_price` | `exchangePriceCalculated` | Voucher value |
| `category` | `categoryFriendlyName` | Console vs games filter |
| `super_category` | `superCatFriendlyName` | High-level group |
| `rating` | `rating` | Quality signal |
| `in_stock_online` | `inStockOnline` | Availability |
| `url` | built from `boxId` | Link back to CeX |
| `scrape_date` | run day | Time-series axis |
| `scraped_at` | run timestamp | Exact collection time |
| `run_id` | per-run uuid prefix | Batch traceability |

Amazon / Currys / eBay have **no free public product-search API** without credentials; the live Django app soft-fails them with public search URLs. The DS notebook currently focuses on CeX as the clean structured source.

Changelog:

- [2027-01-01 — Polished CeX notebook](CHANGELOG.md#2027-01-01--polished-cex-notebook)
- [2026-12-25 — CeX daily snapshot collector](CHANGELOG.md#2026-12-25--cex-daily-snapshot-collector-for-training)


---

## Techniques used

- **Official-first fan-out:** Steam, PSN, Xbox, and Nintendo clients run first; UK physical / used sources follow with soft-fail.
- **Soft-fail architecture:** a blocked or empty retailer returns a usable payload with `search_url` instead of raising and breaking the page.
- **Append-only price history:** market quotes are recorded for charts and exports; personal library purchases stay separate so they cannot distort graphs or alerts.
- **Recorded-price insight:** the existing bounded graph payload is reduced to one market-low observation per local day, then used for its lowest shown value, median, 30-day sample low, confidence level, and plain-language verdict without another query.
- **Hard concurrency budget:** three process-wide pools cap page, bundle, and UK work at 17 lazy threads by default. Deadlines cancel queued work, while one blocked retailer soft-fails without multiplying threads per request.

Signed-in profiles also show each watch's cheapest fresh offer and distance from its target. Targets can be edited inline, including a £0 target for verified free-game alerts. Quotes older than 24 hours are visibly marked for refresh and disappear from current-deal surfaces after seven days.

The signed-in library keeps personal purchases separate from market price history. It records what you paid, retailer/location, date, notes, and completion state; its PS4 shortlist removes matching owned games. The starter button adds the documented three CeX Glasgow purchases without assuming or creating an account.

Home transitions use browser-native scrolling, `IntersectionObserver`, passive events, and animation-frame throttling rather than a UI framework. Mobile cards use horizontal scroll snapping, and `prefers-reduced-motion` disables reveals, smooth scrolling, progress animation, and animated wallpapers.

---

## Low-resource deployment

SQLite stays the zero-service default and uses WAL, normal synchronisation, persistent connections, and immediate write transactions. The local cache is capped at 800 entries. For multiple web workers, set `DATABASE_URL` to PostgreSQL and `CACHE_BACKEND`/`CACHE_LOCATION` to Django's Redis cache; the required drivers are already in `requirements.txt`. Worker and cache limits are documented in `.env.example` and can be lowered on a small machine.

---

## Data-source policy

Public APIs are preferred. BS4 clients read public product-search fields only and use caching, short limits, and graceful fallbacks. Keyshops and open marketplaces are risk-labelled; no price is a guarantee or endorsement. See [SOURCES.md](SOURCES.md).

For the offline CeX training path, only the public Algolia search endpoint is used (no credentials). See [Data Science Price Tracker](Data%20Science%20Price%20Tracker/).

---

## Developer documentation

| Resource | Link |
|----------|------|
| Implementation history (newest first) | [CHANGELOG.md](CHANGELOG.md) |
| File map, flows, tests | [DEVELOPER.md](DEVELOPER.md) |
| Retailer / API policy | [SOURCES.md](SOURCES.md) |
| CeX snapshot collector | [`cex_collect.py`](Data%20Science%20Price%20Tracker/cex_collect.py) |
| DS notebook | [`Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb) |

Stack: Django 5.1+, SQLite or PostgreSQL, requests, BeautifulSoup/lxml, optional Celery/Redis, Django templates, and Chart.js.
