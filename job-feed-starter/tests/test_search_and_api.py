import copy
from fastapi.testclient import TestClient

import jobfeed.api as api_module
from jobfeed.feed import search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-1 years",
        "posted_on": "2026-11-10",
    },
    {
        "id": "2",
        "title": "Senior Data Analyst",
        "company": "Acme Labs",
        "city": "pune",
        "experience": "5+ years",
        "posted_on": "2026-11-25",
    },
    {
        "id": "3",
        "title": "Junior Business Analyst",
        "company": "Beta Corp",
        "city": "PUNE",
        "experience": "Fresher",
        "posted_on": "2026-11-20",
    },
    {
        "id": "4",
        "title": "Backend Engineer",
        "company": "Quanta AI",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-28",
    },
    {
        "id": "5",
        "title": "Frontend Developer",
        "company": "Orbit Retail",
        "city": "Navi Mumbai",
        "experience": "Internship",
        "posted_on": "2026-11-15",
    },
    {
        "id": "6",
        "title": "Product Analyst",
        "company": "Kite Finance",
        "city": "Mumbai",
        "experience": "Fresher",
    },
]


def test_search_no_filters_fresher_only_and_no_mutation():
    snapshot = copy.deepcopy(SAMPLE_JOBS)
    res = search(SAMPLE_JOBS)
    assert SAMPLE_JOBS == snapshot
    assert [j["id"] for j in res] == ["4", "3", "5", "1", "6"]
    assert all(j["city"] != "bangalore" for j in res)

    res_all = search(SAMPLE_JOBS, fresher_only=False)
    assert [j["id"] for j in res_all] == ["4", "2", "3", "5", "1", "6"]


def test_search_city_aliases_and_navi_mumbai_separation():
    res_blr = search(SAMPLE_JOBS, city="  BANGALORE ")
    assert [j["id"] for j in res_blr] == ["4"]
    assert res_blr[0]["city"] == "Bengaluru"

    res_navi = search(SAMPLE_JOBS, city="navi mumbai")
    assert [j["id"] for j in res_navi] == ["5"]

    res_mumbai = search(SAMPLE_JOBS, city="MUMBAI")
    assert [j["id"] for j in res_mumbai] == ["6"]


def test_search_role_contains_and_no_matches():
    res = search(SAMPLE_JOBS, city="pune", role_contains="ANALYST")
    assert [j["id"] for j in res] == ["3", "1"]

    assert search(SAMPLE_JOBS, city="Hyderabad") == []
    assert search(SAMPLE_JOBS, role_contains="DevOps") == []


def test_search_sort_order_newest_first():
    res = search(SAMPLE_JOBS)
    dates = [j.get("posted_on") or "" for j in res]
    assert dates == sorted(dates, reverse=True)
    assert res[-1]["id"] == "6"


def test_api_jobs_endpoint(monkeypatch):
    monkeypatch.setattr(api_module, "load", lambda path=None: SAMPLE_JOBS)
    client = TestClient(api_module.app)

    resp_all = client.get("/jobs")
    assert resp_all.status_code == 200
    assert [j["id"] for j in resp_all.json()] == ["4", "3", "5", "1", "6"]

    resp_alias = client.get("/jobs", params={"city": "bangalore"})
    assert resp_alias.status_code == 200
    assert [j["id"] for j in resp_alias.json()] == ["4"]

    resp_filtered = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp_filtered.status_code == 200
    assert [j["id"] for j in resp_filtered.json()] == ["3", "1"]

    resp_none = client.get("/jobs", params={"city": "Pune", "q": "rust"})
    assert resp_none.status_code == 200
    assert resp_none.json() == []

