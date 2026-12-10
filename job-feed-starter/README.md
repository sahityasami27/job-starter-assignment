# Job Feed Starter

A small Python project that cleans raw job listings in `data/jobs.json` (325 fictional posts) into a deduplicated, newest-first feed for freshers, and exposes it through a FastAPI endpoint and a mobile-first static web page.

## What Is Inside

- `jobfeed/feed.py` — Core cleaning, deduplication, fresher filtering, and `search()` logic (no web dependencies).
- `jobfeed/api.py` — FastAPI app exposing `GET /jobs`.
- `build_static.py` — Generates `docs/jobs.json` from `data/jobs.json` using the Python feed functions.
- `docs/` — Plain HTML, CSS, and JS static page (`index.html`, `styles.css`, `app.js`, `jobs.json`) ready for GitHub Pages or Netlify.
- `tests/` — Pytest suite (`test_feed.py`, `test_feed_fixes.py`, `test_search_and_api.py`).
- `NOTES.md` — Short summary of bugs fixed, changes made, and judgment calls.

## How Cleaning and Filtering Work

- **City names (`normalize_city`)**: Trims extra spaces and maps aliases in any case (`bangalore` → `Bengaluru`, `gurgaon` → `Gurugram`, `delhi` → `New Delhi`), while keeping `Navi Mumbai` separate from `Mumbai`.
- **Fresher check (`min_years`, `is_fresher`)**: Treats `"Fresher"` and `"Internship"` as `0` years, picks the lowest number in the experience text (so `"0-2 yrs"` becomes `0`), and keeps roles accepting `0` or `1` year.
- **Deduplication (`dedupe`)**: Groups duplicates by company, title, and normalized city (ignoring case and surrounding spaces). When duplicates collide, a fresher post always wins over a non-fresher post; otherwise the newest `posted_on` wins. Missing `experience` or `posted_on` fields are handled safely.
- **Search (`search`)**: Filters deduped jobs by normalized `city`, case-insensitive title match (`role_contains`), and `fresher_only` (`True` by default), returning copies sorted newest first without modifying the input list.

## Setup and Tests

Install the dependencies (from the `job-feed-starter/` directory):

```bash
python -m pip install pytest fastapi uvicorn httpx
```

Run all tests:

```bash
python -m pytest -v
```

## Run the FastAPI Endpoint

Start the API server:

```bash
python -m uvicorn jobfeed.api:app --reload
```

Query jobs in your browser or with curl:

- All fresher jobs (newest first): `http://127.0.0.1:8000/jobs`
- Filtered by city and title: `http://127.0.0.1:8000/jobs?city=Pune&q=analyst`
- Include senior roles too: `http://127.0.0.1:8000/jobs?fresher_only=false`

## Build, Preview, and Deploy the Static Page

Regenerate `docs/jobs.json` from `data/jobs.json` using Python so cleaning rules stay in one place:

```bash
python build_static.py
```

Preview locally over HTTP (opening `index.html` directly via `file://` blocks `fetch("./jobs.json")`):

```bash
python -m http.server 8000 --directory docs
```

Then open `http://127.0.0.1:8000/`.

To deploy:
- **GitHub Pages:** In your repository's **Settings → Pages**, deploy from branch `main` and folder `/docs`.
- **Netlify:** Set build command to `python build_static.py` and publish directory to `docs` (or upload the `docs/` folder directly).
