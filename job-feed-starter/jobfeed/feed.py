"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    by_key, out = {}, []
    for j in jobs:
        k = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]).lower())
        rank = (is_fresher(j), j.get("posted_on") or "")
        if k not in by_key:
            by_key[k] = (len(out), rank)
            out.append(j)
        else:
            idx, best_rank = by_key[k]
            if rank > best_rank:
                by_key[k] = (idx, rank)
                out[idx] = j
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter deduped jobs by city, title substring, and fresher status, newest first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)
    ]
    if city and city.strip():
        target = normalize_city(city)
        results = [j for j in results if j["city"] == target]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        results = [j for j in results if q in j["title"].lower()]
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
