from jobfeed.feed import normalize_city, min_years, is_fresher, dedupe, fresher_feed


def test_normalize_city_spaces_case_and_navi_mumbai():
    assert normalize_city("  bangalore  ") == "Bengaluru"
    assert normalize_city(" GURGAON ") == "Gurugram"
    assert normalize_city(" delhi") == "New Delhi"
    assert normalize_city("navi mumbai") == "Navi Mumbai"
    assert normalize_city("  Navi Mumbai  ") == "Navi Mumbai"
    assert normalize_city("mumbai") == "Mumbai"


def test_min_years_lowest_number_and_missing():
    assert min_years("2-5 years") == 2
    assert min_years("1 to 3 years") == 1
    assert min_years("max 4, min 0 years") == 0
    assert min_years("Fresher") == 0
    assert min_years("Internship") == 0
    assert min_years("") is None
    assert min_years(None) is None


def test_dedupe_normalized_city_and_case():
    a = {"company": "Acme Labs", "title": "Backend Engineer", "city": "bangalore"}
    b = {"company": "acme labs", "title": "backend engineer", "city": "  Bengaluru "}
    assert len(dedupe([a, b])) == 1


def test_dedupe_prefers_fresher_over_senior_and_newest_posted_on():
    senior_newer = {
        "id": "1",
        "company": "Acme Labs",
        "title": "Data Analyst",
        "city": "Delhi",
        "experience": "5+ years",
        "posted_on": "2026-11-30",
    }
    fresher_older = {
        "id": "2",
        "company": "acme labs",
        "title": "data analyst",
        "city": "New Delhi",
        "experience": "0-1 years",
        "posted_on": "2026-11-01",
    }
    res = dedupe([senior_newer, fresher_older])
    assert len(res) == 1
    assert res[0]["id"] == "2"

    fresher_newer = {
        "id": "3",
        "company": "Acme Labs",
        "title": "Data Analyst",
        "city": "new delhi",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-15",
    }
    res2 = dedupe([fresher_older, fresher_newer])
    assert len(res2) == 1
    assert res2[0]["id"] == "3"


def test_dedupe_handles_missing_experience_and_posted_on():
    no_fields = {"id": "1", "company": "Acme", "title": "Dev", "city": "Pune"}
    has_date = {"id": "2", "company": "Acme", "title": "Dev", "city": "pune", "posted_on": "2026-11-10"}
    res = dedupe([no_fields, has_date])
    assert len(res) == 1
    assert res[0]["id"] == "2"

    fresher_no_date = {"id": "3", "company": "Acme", "title": "Dev", "city": "PUNE", "experience": "Fresher"}
    res2 = dedupe([has_date, fresher_no_date])
    assert len(res2) == 1
    assert res2[0]["id"] == "3"


def test_fresher_feed_not_hidden_by_senior_post():
    senior = {
        "id": "1",
        "company": "Quanta AI",
        "title": "Software Engineer",
        "city": "Gurgaon",
        "experience": "3-5 years",
        "posted_on": "2026-11-29",
    }
    fresher = {
        "id": "2",
        "company": "Quanta AI",
        "title": "software engineer",
        "city": "Gurugram",
        "experience": "0-1 years",
        "posted_on": "2026-11-05",
    }
    feed = fresher_feed([senior, fresher])
    assert len(feed) == 1
    assert feed[0]["id"] == "2"
    assert feed[0]["city"] == "Gurugram"

