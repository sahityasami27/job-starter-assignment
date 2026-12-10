# Notes
- **What broke:** `normalize_city` missed uppercase aliases and mapped `"navi mumbai"` to `"Mumbai"`; `min_years` returned `nums[-1]` (highest instead of lowest); `is_fresher` failed when `experience` was missing; `dedupe` matched raw strings and let earlier senior or older posts hide fresher or newer ones.
- **What changed:** Fixed `normalize_city`, `min_years`, `is_fresher`, and `dedupe` in `jobfeed/feed.py`, and added `search(jobs, city, role_contains, fresher_only)` returning newest-first copies.
- **Added:** FastAPI `GET /jobs` endpoint (`jobfeed/api.py`), static JSON generator (`build_static.py` -> `docs/jobs.json`), static UI (`docs/index.html`, `docs/styles.css`, `docs/app.js`), and tests (`tests/test_feed_fixes.py`, `tests/test_search_and_api.py`).
- **Removed:** Removed `"navi mumbai": "Mumbai"` from `CITY_ALIASES`, `nums[-1]` from `min_years`, and the case-sensitive `seen` set in `dedupe`; left `tests/test_feed.py` and `data/jobs.json` untouched.
- **Judgment calls:** Ranked `dedupe` collisions by `(is_fresher(j), j.get("posted_on") or "")` keeping the first seen item on ties, stripped whitespace when matching `company`/`title`/`city`, and returned unmutated dicts from `dedupe`.
- **Separation:** Kept FastAPI out of `jobfeed/feed.py` (`jobfeed/api.py` loads `data/jobs.json` via `DATA_PATH`) and pre-cleaned `docs/jobs.json` in Python so JS only filters and renders via `textContent`.

