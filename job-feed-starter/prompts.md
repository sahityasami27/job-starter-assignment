# Prompts to Finish `job-feed-starter`




## 1. Fix Core Feed Bugs & Add Edge-Case Tests

```text
Inspect ISSUE.md, jobfeed/feed.py, tests/test_feed.py, and data/jobs.json before making any edits.

Fix the bugs in jobfeed/feed.py without modifying tests/test_feed.py or renaming existing public functions (hidden tests rely on them):
1. normalize_city: match CITY_ALIASES regardless of case and surrounding whitespace, and keep "Navi Mumbai" separate from "Mumbai".
2. min_years / is_fresher: return the lowest number in the experience string (while keeping "fresher"/"intern" as 0), and handle missing or empty experience values without raising KeyError or AttributeError.
3. dedupe: deduplicate by company + title + normalized city (case-insensitive, trimmed). On collisions, never let a non-fresher post replace or hide a fresher post; otherwise keep the newest posted_on. Still work when experience or posted_on is missing.
4. fresher_feed: ensure senior duplicates never hide fresher posts for the same role/company/city.

Keep the diff minimal. First share a short plan and any edge-case ambiguities (such as tie-breaking when fresher status and posted_on match). Once confirmed, implement the fix, add unit tests covering the new edge cases in a separate test file under tests/, and run pytest.
```

---

## 2. Implement `search()` and Expose `GET /jobs`

```text
Add search(jobs, city=None, role_contains=None, fresher_only=True) to jobfeed/feed.py:
- Reuse normalize_city, dedupe, and is_fresher/fresher_feed instead of duplicating logic.
- Match city using normalize_city (supporting aliases and arbitrary casing) and role_contains as a case-insensitive substring match on title.
- Sort results newest first by posted_on (safely handling missing posted_on) and never mutate the input list or job dicts.

Expose this via FastAPI as GET /jobs (supporting query params city, q, and optional fresher_only=True) in a separate module (jobfeed/api.py) so jobfeed/feed.py stays free of web framework dependencies. Make sure data/jobs.json resolves reliably regardless of working directory.

Add tests in a new test file covering: no filters, city aliases, Navi Mumbai vs Mumbai, no matches, sort order, non-mutation, and the /jobs HTTP endpoint. Run the full pytest suite and give me the uvicorn run command.
```

---

## 3. Build the Mobile-First Static Frontend

```text
Build a single mobile-first static page in docs/ (plain HTML, CSS, and JS) deployable on GitHub Pages or Netlify:
- Add a Python script (build_static.py) that reads data/jobs.json and calls load() + search(..., fresher_only=True) from jobfeed/feed.py to generate docs/jobs.json, so cleaning/dedupe/sorting logic lives only in Python.
- Provide a city dropdown (populated from the cleaned cities), a role-title search input, and a clear-filters button, all properly labelled.
- Show a live result count, a clear empty state when nothing matches, and an error banner if jobs.json fails to load.
- Render all job fields with textContent (never innerHTML) and validate link URLs to allow only http/https.
- Keep it responsive and accessible on mobile (48px+ tap targets, no horizontal overflow, keyboard focus styles).

Generate docs/jobs.json, verify the static files load cleanly over a local HTTP server, and tell me how to test locally and deploy to GitHub Pages or Netlify.
```

---

## 4. Write `NOTES.md` and Clean Up `README.md`

```text
1. Create NOTES.md (max 10 lines) in plain language based strictly on the actual changes made: what broke, what changed/was added, what was removed, and the main judgment calls (e.g., dedupe tie-breaking, keeping FastAPI separate from feed.py, pre-generating docs/jobs.json in Python).
2. Rewrite README.md clearly so another developer can understand how cleaning/filtering work, install dependencies, run pytest, start the FastAPI server, regenerate docs/jobs.json, preview the static site locally, and deploy it.
```

---

## 5. Final Verification & Repo Handoff

```text
Run the full pytest suite to confirm all existing and new tests pass, regenerate docs/jobs.json to verify it stays in sync with data/jobs.json, and check that no temporary files or broken links remain. If preparing to push to GitHub, add a .gitignore for __pycache__/ and .pytest_cache/ before committing.
```

