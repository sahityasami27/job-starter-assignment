"""FastAPI app exposing the job feed search endpoint."""
from pathlib import Path
from fastapi import FastAPI
from jobfeed.feed import load, search

app = FastAPI()
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(load(DATA_PATH), city=city, role_contains=q, fresher_only=fresher_only)

