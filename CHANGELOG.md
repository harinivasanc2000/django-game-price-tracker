# Changelog

**Rule:** Never overwrite past entries. Always **prepend** new sections at the top (newest first).

---

## 2027-01-01 — What is actually in the repo

Checked `main` at commit `244a18d` against the docs. Four paths changed since `e071a71` (2026-12-28). Nothing else in the Django app changed in that range. This entry corrects the docs. It does not delete or restore code.

### Files confirmed

| Path | Status on `main` | What that means |
|------|------------------|-----------------|
| `Data Science Price Tracker/Webscrapping.ipynb` | Replaced in `8aa69df` (19,062 bytes, 17 cells, no saved outputs) | This is the collector. It does not import another module. |
| `Data Science Price Tracker/cex_products.csv` | Grown in `244a18d` | History file. Same 14 columns. 1,834 rows became 2,202. 368 rows added, 0 removed. |
| `README.md` | Edited in `65750e2`, corrected again with this entry | Must match the files that exist. |
| `CHANGELOG.md` | Edited in `e252ea7`, extended here | Newest section stays on top. Older sections were not rewritten. |
| `Data Science Price Tracker/cex_collect.py` | **Removed** in `fd2dc44` (2026-12-25, 259 lines) | The commit message says "deleted cex.py file". The file deleted was `cex_collect.py`, not `apps/games/clients/cex.py`. |
| `apps/games/clients/cex.py` | Still present | Django's live CeX client. Unrelated to the notebook. |
| `Data Science Price Tracker/Readme.rtf` | Unchanged | Personal goal notes only. |

The 2027-01-01 polish note below still said `cex_collect.py` was on disk. That was wrong. It had already been deleted.

### Concepts, in the order the notebook uses them

**Panel, not a single time series.** A time series is one measurement over time. This file is a panel: many products (`box_id`) observed on many days (`scrape_date`). Training later asks "for this box, what happened after this day?"

**`box_id` is the identity.** CeX calls it `boxId`. The same console on Monday and Thursday must share this id or you cannot compute a change. Title text is not a safe key.

**`scrape_date` is the day key. `scraped_at` is the clock.** `scrape_date` is `YYYY-MM-DD` from the machine running the notebook. `scraped_at` is the full ISO time of that same run. `run_id` is an 8-character id copied onto every row of that run so you can see which rows were collected together.

**Deduping is not deleting history.** Inside one run, the same `box_id` can appear in "ps4 console" and again in another term. The notebook keeps one of those. Across days, the save step keeps one row per `(box_id, scrape_date)`. A second run on the same calendar day replaces that day's row. A run on a new day adds rows. Past days stay.

**`previous_price` is not our history.** It is CeX's own previous price on that listing. Our history is the earlier rows in `cex_products.csv` for the same `box_id`.

**`price_delta` is a calculation, not a stored column.** Sort by `box_id`, then `scrape_date`. Subtract the previous `sell_price` from the current one. The last notebook cell does this in memory. The CSV columns are unchanged.

**Soft-fail.** If CeX returns a non-200 status, the connection fails, or the body is not JSON, `search_term` returns `None` and that page stops. The script does not crash on `data`, and it does not wipe the CSV.

### What the 2027-01-01 CSV append actually contains

Commit `244a18d` only touched `cex_products.csv`.

| Day | Rows | `run_id` |
|-----|------|----------|
| 2026-12-11 | 100 | blank. Use `scraped_at` |
| 2026-12-25 | 445 | `4672e4c4` |
| 2026-12-25 | 368 | blank `scrape_date`, timestamp still that day |
| 2026-12-26 | 445 | `93b20e02` |
| 2026-12-28 | 445 | `d126acf6` |
| 2027-01-01 | 368 | `a3351e27` (the rows added in `244a18d`) |
| blank day | 31 | both date fields empty |

499 rows still have an empty `scrape_date`. That count did not change in `244a18d`.

### Why training has not started

For every `box_id` that appears on more than one real day, `sell_price` is the same number. **0 of 545** dated boxes have more than one sell price. A model of "will the sell price move?" would only learn "never".

Two weaker labels do move, and they are not enough for the price project:

- `cash_price` differs across days for 11 boxes
- `in_stock_online` differs across days for 59 boxes

Keep the daily notebook run. The first day a matched `box_id` changes `sell_price` is the first day a sell-price label exists.

### Notebook sections (so a later diff is easy to check)

1. Packages — `ensure_packages`
2. Imports and the CeX, Amazon, Currys, and eBay URLs. Only CeX is called.
3. `search_term` and `extract_product`
4. Six search terms, 4 pages, console filter, in-run `box_id` dedupe
5. Preview of the first 8 rows
6. Stamp and save, `DEDUPE_DAILY = True`
7. In-memory `price_delta`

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

Correction (see the entry above): `cex_collect.py` was already gone. Commit `fd2dc44` on 2026-12-25 deleted it. This bullet used to say it was still on disk.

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
