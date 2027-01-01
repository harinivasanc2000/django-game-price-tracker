# Changelog

**Rule:** Never overwrite past entries. Always **prepend** new sections at the top (newest first).

---

## 2027-01-01 — Polished CeX notebook

Self-contained rewrite of [`Data Science Price Tracker/Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb). Same daily panel; easier to run and explain. Does not replace [`cex_collect.py`](Data%20Science%20Price%20Tracker/cex_collect.py).

### Changed
- Notebook is no longer a thin wrapper. It owns search, extract, stamp, save, and price-delta cells
- Numbered sections: packages, endpoints, search, collect, preview, stamp/save, price changes
- `search_term` soft-fails on network errors, non-200, and bad JSON (`verbose=False` in the daily loop)
- In-run dedupe on `box_id` before stamping (one console can match several search terms)
- Preview is the first 8 rows instead of printing every product
- Empty collection does not rewrite `cex_products.csv`

### Kept
- Public CeX search only: `POST https://search.webuy.io/1/indexes/*/queries` (`prod_cex_uk`), no credentials
- Console filter: category contains `console`
- Daily keys: `scrape_date`, `scraped_at`, `run_id`
- One history row per `(box_id, scrape_date)` when `DEDUPE_DAILY = True`
- `price_delta` = today's `sell_price` minus the previous scrape of the same `box_id`

### Unchanged
- Django app, retailer clients, and previous changelog entries
- `cex_collect.py` still on disk for scripted runs

---

## 2026-12-25 — CeX daily snapshot collector for training

Offline **Data Science Price Tracker** path for structured CeX console prices, separate from the live Django request cycle.

### Added
- [`Data Science Price Tracker/cex_collect.py`](Data%20Science%20Price%20Tracker/cex_collect.py) — public Algolia collector (`POST https://search.webuy.io/1/indexes/*/queries`, index `prod_cex_uk`)
- [`Data Science Price Tracker/Webscrapping.ipynb`](Data%20Science%20Price%20Tracker/Webscrapping.ipynb) — thin notebook that imports the module and runs a full snapshot
- Time-series stamping on every run: `scrape_date` (YYYY-MM-DD), `scraped_at` (ISO), `run_id` (batch id)
- `append_deduped()` — one row per `(box_id, scrape_date)` for clean daily training tables
- `append_plain()` — optional full multi-run history on the same day
- `price_changes()` — day-over-day `sell_price` deltas for QA and feature engineering
- `collect_and_save()` — single entry point: collect consoles → stamp → save

### Design notes
- Console-only filter via `categoryFriendlyName` containing `"console"`
- In-run dedupe on `box_id`; cross-day history keyed by `box_id` + `scrape_date`
- No credentials / no login; soft-fail on non-200 responses
- Training-oriented columns: sell / previous / cash / exchange prices, rating, stock, category, URL
- README documents the DS path and links here for trackability

### Out of scope (this entry)
- Amazon / Currys / eBay remain soft-fail in the Django app (no free public product-search API without credentials)
- Live Django clients under `apps/games/clients/` unchanged by this offline module

---

## 2026-09-07 — Private PS4 purchase checklist

- Added a signed-in owned-game library with purchase price, retailer, location, date, notes, and a playable/completed checklist state
- Added a one-click starter import for the three CeX Glasgow purchases: God of War (2018) at £8, Batman: Arkham Knight at £6, and Assassin's Creed Valhalla at £6
- Added a cached PS4 deal shortlist that removes matching owned titles plus a direct pre-owned UK shop search; local branch stock is clearly presented as requiring confirmation
- Kept ownership separate from append-only market history so personal purchases cannot distort graphs, deal rankings, or alerts
- Added a lightweight local sign-up route so a fresh installation can use private libraries and watches without first creating an account from the command line

## 2026-09-05 — Experimental home-feed follow-up

- Refined experimental home-feed behaviour and polish following the 2026-09-02 platform feeds work

## 2026-09-02 — Dynamic platform home feeds and motion polish

- Dynamic PC/PS4/PS5/Xbox/Switch UK deal feeds (`?platform=ps4` works without JavaScript)
- Cached `/api/home-deals/` HTML fragment for the platform selector
- Motion polish with `IntersectionObserver`, passive events, and `prefers-reduced-motion` respect

## 2026-09-02 — Price insights, smarter watches, and focused exports

- Recorded-price insight from bounded daily market-low observations
- Smarter watches with inline target edits and £0 free-game alerts
- Focused export endpoints for tracked offers and training CSV

## 2026-08-31 — Small reliability follow-up

- Reliability and cache soft-fail improvements across retailer clients

## 2026-08-30 — Cross-platform history, fixed resource ceilings, and correctness pass

### Compact all-platform price history
- Cross-platform history coalescing and stock-aware current offers
- Expired unconfirmed quotes from current deal cards after seven days while retaining append-only history for charts

### Low-resource / fast-result architecture
- Bounded the local memory cache at 800 entries, retained short blocked-result TTLs, and enabled SQLite WAL, normal synchronisation, persistent connections, and `BEGIN IMMEDIATE` writes
- Reduced home cold-start fan-out, reused bundle/client caches across pages and background refreshes, and kept Redis/PostgreSQL optional so the default local install remains zero-service
- Raised the supported Django floor to 5.1 for the SQLite transaction settings and consolidated Beat configuration so the environment-controlled 12-hour sweep cannot be overwritten during Celery startup

### Deals, filters, graphs, and safety
- Required numeric and Roman-numeral title markers, fixing RDR 2, Resident Evil 4, Football Manager 2024, Cyberpunk 2077, and Final Fantasy VII matching their base/other entries
- Fixed reversed platform price bounds, invalid conditions/platforms/countries, bounded numeric inputs, unknown/free rows outside an active band, and persistent non-HTTP retailer/news URLs
- Removed explicitly sold-out rows from top picks, alerts, current comparison offers, and best/average chart series
- Preserved periodic confirmations during flat-price graph compaction and changed Chart.js to real elapsed-time spacing on a linear epoch axis
- Replaced partial platform AJAX updates with cached full filtered navigation so official panels, links, source counts, top pick, and graph update atomically
- Made autocomplete abort/version stale requests, reset keyboard state, refresh platform links, and expose combobox/listbox semantics; added tracked-drawer modal focus management

### Documentation and regression coverage
- Corrected UK source/API descriptions, Steam/PSN-only full-game filtering, CeX API-first behavior, current environment variables, and platform navigation documentation
- Added deterministic regressions for cross-platform history/coalescing/stock changes, cache single-flight, sequel matching, latest current offers, graph freshness/time data, malformed filters, unsafe links, autocomplete races, and drawer accessibility

## 2026-08-28 — UK/BS4, advanced search, graphs, and full polish

### UK stores + BeautifulSoup
- Expanded automatic UK physical searches from 7 to **11 sources**: CeX, MusicMagpie, eBay UK, GAME, Argos, Currys, Smyths, The Game Collection, Hit, ShopTo, and SimplyGames; Amazon UK remains a separate best-effort source
- Wired every new specialist through the detail page, platform JSON API, AJAX platform switching, current-offer summary, cheapest-local ranking, and price graph
- Added a grouped **32-destination** all-platform directory covering official stores, PC retailers/comparison sites, UK shops, used sellers, marketplaces, and link-only social/classified searches
- Hardened public HTML fetching with thread-local pooled sessions, bounded responses/timeouts, block-page detection, gzip-safe headers, and soft-fail browser links
- Improved BS4 accuracy with recursive JSON-LD Product/ItemList parsing, direct product-link host allowlists, stock-aware deduplication, finite ratings/prices, and current-price detection that rejects years, RRP/“was” values, instalments, and foreign currency

### Search + filtering
- Added paid/free availability, verified minimum discount, new/used UK-link condition, full-games-only filtering, PS4/PS5 metadata filtering, and selectable 5/10/16 results per platform
- Added title-match, smart-value, price up/down, discount, cash-saving, and accent-insensitive name sorts across **all** platform buckets
- Smart value uses a relevance-dominant multi-objective score with discount/cash-saving evidence and logarithmic price dampening; unknown, NaN, and infinite prices always sort last
- Fixed max-price searches retaining unknown rows, descending price putting unknown rows first, invalid/reversed bounds, duplicate results, and control-character query joining
- Rebuilt remote autocomplete rows with DOM text nodes instead of `innerHTML`

### Graphs
- Chart.js elapsed-time axis and seller colour series beyond 12 stores

### Price correctness + performance
- Hard concurrency budget: three process-wide pools cap page, bundle, and UK work; one blocked retailer soft-fails without multiplying threads per request

### Runability + documentation + tests
- `run.sh`, DEVELOPER.md, SOURCES.md, regression suite

## 2026-11-23 — Depth-1 gradient booster on tracked history

- Depth-1 gradient booster on tracked price history for insight surfaces

## 2026-10-05 — Fix Celery refresh + stronger franchise guards

### Bug fix (critical)
- Celery refresh reliability so the 12-hour schedule cannot be overwritten during startup

### Title matching
- Stronger franchise / sequel guards for numbered and Roman-numeral titles
