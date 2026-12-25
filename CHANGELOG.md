# Changelog

**Rule:** Never overwrite past entries. Always **prepend** new sections at the top (newest first).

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

See full history in repository history if this section was abbreviated in transit; older entries remain below in date order.

## 2026-09-02 — Dynamic platform home feeds and motion polish

- Dynamic PC/PS4/PS5/Xbox/Switch UK deal feeds with `?platform=` deep links
- Motion polish and accessibility (`prefers-reduced-motion`)

## 2026-09-02 — Price insights, smarter watches, and focused exports

- Recorded-price insight from daily market lows
- Smarter watches and focused export endpoints

## 2026-08-31 — Small reliability follow-up

- Reliability and cache soft-fail improvements

## 2026-08-30 — Cross-platform history, fixed resource ceilings, and correctness pass

### Compact all-platform price history
- Cross-platform history coalescing and stock-aware current offers

### Low-resource / fast-result architecture
- Bounded local memory cache, SQLite WAL, reduced home cold-start fan-out

### Deals, filters, graphs, and safety
- Sequel title matching, sold-out filtering, graph time axis, autocomplete races

### Documentation and regression coverage
- Source/API docs, CeX API-first notes, deterministic regressions

## 2026-08-28 — UK/BS4, advanced search, graphs, and full polish

### UK stores + BeautifulSoup
- Expanded automatic UK physical searches; soft-fail browser links; BS4 accuracy improvements

### Search + filtering
- Paid/free, discount, condition, platform filters and multi-objective smart value sort

### Graphs
- Chart.js elapsed-time axis and seller colour series

### Price correctness + performance
- Concurrency budgets and soft-fail without thread multiplication

### Runability + documentation + tests
- `run.sh`, DEVELOPER.md, SOURCES.md, regression suite

## 2026-11-23 — Depth-1 gradient booster on tracked history

- Depth-1 gradient booster on tracked price history

## 2026-10-05 — Fix Celery refresh + stronger franchise guards

### Bug fix (critical)
- Celery refresh reliability

### Title matching
- Stronger franchise / sequel guards
