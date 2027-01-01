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

Offline companion under [`Data Science Price Tracker/`](Data%20Science%20Price%20Tracker/). It stores **one row per console per calendar day** so later training can see price changes. It does not run inside a Django request.

### Files that exist now

| Path | Role |
|------|------|
| [`Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb) | The only collector. Run all cells once per day. |
| [`cex_products.csv`](Data%20Science%20Price%20Tracker/cex_products.csv) | Growing history. Not replaced per day. |
| [`Readme.rtf`](Data%20Science%20Price%20Tracker/Readme.rtf) | Original goal notes (scrape, clean, model, scale). Not executable. |

`cex_collect.py` was removed on 2026-12-25 in commit `fd2dc44`. Do not run it. The live Django client [`apps/games/clients/cex.py`](apps/games/clients/cex.py) is a different file and is still in the app.

### What one daily run does

1. `POST https://search.webuy.io/1/indexes/*/queries` with index `prod_cex_uk`. No login.
2. Search six console terms, pages 0–3, 100 hits per page.
3. Keep a hit only if `category` contains `console`.
4. Drop duplicate `box_id`s inside that run.
5. Stamp every kept row with the same `scrape_date`, `scraped_at`, and `run_id`.
6. Read `cex_products.csv` if it exists, append today's rows, then keep the latest row for each `(box_id, scrape_date)`.
7. `price_delta` is this row's `sell_price` minus the previous saved `sell_price` for the same `box_id`. It is computed when you run the last cell. It is not a column stored in the CSV.

An empty run does not rewrite the CSV. Running twice on the same calendar day replaces that day's row for each `box_id`. Older dates stay.

### Quick run

```bash
cd "Data Science Price Tracker"
# open Webscrapping.ipynb and run every cell, once per day
```

### Columns in cex_products.csv

| Column | Comes from | Use |
|--------|------------|-----|
| `box_id` | CeX `boxId` | Same physical listing across days |
| `title` | `boxName` | Name, storage, boxed/unboxed text |
| `sell_price` | `sellPrice` | Price you pay CeX. This is the training target |
| `previous_price` | `previousPrice` | CeX's own "was" price, not our history |
| `cash_price` | `cashPriceCalculated` | What CeX pays in cash |
| `exchange_price` | `exchangePriceCalculated` | What CeX pays in voucher |
| `category` | `categoryFriendlyName` | Filter, for example Playstation 4 Consoles |
| `super_category` | `superCatFriendlyName` | Gaming or Computing |
| `rating` | `rating` | Listing rating |
| `in_stock_online` | `inStockOnline` | True/False that day |
| `url` | built from `boxId` | Link back to the product |
| `scrape_date` | notebook clock, `YYYY-MM-DD` | Day axis. Missing on 499 older rows |
| `scraped_at` | notebook clock, ISO | Exact run time |
| `run_id` | 8-char id | All rows from one notebook run share it |

### History on main after commit 244a18d

| Day | Rows | `run_id` |
|-----|------|----------|
| 2026-12-11 | 100 | blank. Day taken from `scraped_at` |
| 2026-12-25 | 445 | `4672e4c4` |
| 2026-12-25 | 368 | blank `scrape_date`, `scraped_at` is that day |
| 2026-12-26 | 445 | `93b20e02` |
| 2026-12-28 | 445 | `d126acf6` |
| 2027-01-01 | 368 | `a3351e27` |
| no usable day | 31 | `scrape_date` and `scraped_at` both blank |

2,202 rows, 14 columns, 0 rows deleted by the 2027-01-01 append. Across boxes that appear on more than one day, **`sell_price` has not changed yet** (0 of 545 dated boxes). Stock and cash/exchange have moved for a small number of boxes. There is not yet a sell-price-change label to train.

Amazon, Currys, and eBay are not collected here. The Django app still soft-fails those sources.

Changelog:

- [2027-01-01 — What is actually in the repo](CHANGELOG.md#2027-01-01--what-is-actually-in-the-repo)
- [2027-01-01 — Polished CeX notebook](CHANGELOG.md#2027-01-01--polished-cex-notebook)
- [2026-12-25 — CeX daily snapshot collector](CHANGELOG.md#2026-12-25--cex-daily-snapshot-collector-for-training)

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
| CeX daily collector | [`Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb) |

Stack: Django 5.1+, SQLite or PostgreSQL, requests, BeautifulSoup/lxml, optional Celery/Redis, Django templates, and Chart.js.
