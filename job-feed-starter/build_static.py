"""Generate docs/jobs.json from data/jobs.json using jobfeed.feed functions."""
import json
from pathlib import Path

from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data" / "jobs.json"
OUTPUT = ROOT / "docs" / "jobs.json"


def build() -> list[dict]:
    jobs = load(SOURCE)
    cleaned = search(jobs, fresher_only=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(cleaned, indent=2) + "\n", encoding="utf-8")
    return cleaned


if __name__ == "__main__":
    items = build()
    print(f"Wrote {len(items)} fresher jobs to {OUTPUT.relative_to(ROOT)}")

