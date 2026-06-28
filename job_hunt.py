"""AI Job-Hunt Engine - Stage 1: fetch and filter remote jobs.

Pulls live remote jobs from the Remotive public API, filters them to the
roles you care about, and saves a clean snapshot you can review every day.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

import requests

REMOTIVE_API = "https://remotive.com/api/remote-jobs"

# The roles you are targeting. Edit these freely.
SEARCH_TERMS = ["python", "ai engineer", "automation", "machine learning"]

# Keep only jobs whose required location contains one of these (case-insensitive).
# An empty/unspecified location is treated as open to everyone.
LOCATION_ALLOWLIST = ["worldwide", "anywhere", "europe", "uk", "india", "emea", "usa"]

DATA_DIR = pathlib.Path(__file__).parent / "data"


def fetch_jobs(search: str, limit: int = 50) -> list[dict]:
    """Return raw job dicts from Remotive for a single search term."""
    response = requests.get(
        REMOTIVE_API,
        params={"search": search, "limit": limit},
        headers={"User-Agent": "ai-job-hunt-engine/0.1"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json().get("jobs", [])


def location_allowed(job: dict) -> bool:
    location = (job.get("candidate_required_location") or "").lower()
    if not location:
        return True
    return any(allowed in location for allowed in LOCATION_ALLOWLIST)


def collect_jobs() -> list[dict]:
    """Fetch every search term, drop duplicates, keep allowed locations."""
    seen_ids: set[int] = set()
    results: list[dict] = []

    for term in SEARCH_TERMS:
        for job in fetch_jobs(term):
            job_id = job.get("id")
            if job_id in seen_ids or not location_allowed(job):
                continue
            seen_ids.add(job_id)
            results.append(
                {
                    "title": (job.get("title") or "").strip(),
                    "company": (job.get("company_name") or "").strip(),
                    "location": (job.get("candidate_required_location") or "").strip(),
                    "type": (job.get("job_type") or "").strip(),
                    "posted": (job.get("publication_date") or "")[:10],
                    "url": job.get("url", ""),
                }
            )

    results.sort(key=lambda job: job["posted"], reverse=True)
    return results


def save_snapshot(jobs: list[dict]) -> tuple[pathlib.Path, pathlib.Path]:
    """Write the job list to dated CSV and JSON files; return their paths."""
    DATA_DIR.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d")
    json_path = DATA_DIR / f"jobs_{stamp}.json"
    csv_path = DATA_DIR / f"jobs_{stamp}.csv"

    json_path.write_text(json.dumps(jobs, indent=2), encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(jobs[0].keys()))
        writer.writeheader()
        writer.writerows(jobs)

    return json_path, csv_path


def main() -> int:
    print("Searching remote jobs for:", ", ".join(SEARCH_TERMS))
    try:
        jobs = collect_jobs()
    except requests.RequestException as error:
        print(f"Network error while fetching jobs: {error}", file=sys.stderr)
        return 1

    if not jobs:
        print("No matching jobs found right now. Try different search terms.")
        return 0

    print(f"\nFound {len(jobs)} matching roles. Showing the 10 most recent:\n")
    for job in jobs[:10]:
        print(f"  - {job['title']}  |  {job['company']}")
        print(f"    {job['location'] or 'Open location'} | {job['type'] or 'n/a'} | posted {job['posted']}")
        print(f"    {job['url']}\n")

    json_path, csv_path = save_snapshot(jobs)
    print(f"Saved {len(jobs)} jobs to:\n  {csv_path}\n  {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
