"""
Quick test script for verifying your JSearch API subscription is active.

Run this BEFORE starting the full Flask app, to confirm your RapidAPI key
works with JSearch (not just Alpha Vantage).

Usage:
    python test_jsearch.py
    python test_jsearch.py "Python Developer in Bangalore"
"""

import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "jsearch.p.rapidapi.com"
URL = "https://jsearch.p.rapidapi.com/search-v2"


def main():
    if not RAPIDAPI_KEY:
        print("❌ No RAPIDAPI_KEY found. Make sure .env exists and has RAPIDAPI_KEY set.")
        sys.exit(1)

    query = sys.argv[1] if len(sys.argv) > 1 else "Data Analyst in Lucknow"
    print(f"🔎 Testing JSearch API with query: '{query}'")
    print(f"🔑 Using key: {RAPIDAPI_KEY[:8]}...{RAPIDAPI_KEY[-4:]}")

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }
    params = {"query": query, "country": "in", "num_pages": "1", "date_posted": "all"}

    try:
        resp = requests.get(URL, headers=headers, params=params, timeout=15)
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        sys.exit(1)

    print(f"\nHTTP Status: {resp.status_code}")

    if resp.status_code == 200:
        data = resp.json()
        raw = data.get("data", [])

        # search-v2 may return data as a list, OR as a dict like {"jobs": [...], "cursor": "..."}
        if isinstance(raw, dict):
            jobs = raw.get("jobs") or raw.get("results") or []
            print(f"(Note: 'data' was a dict with keys: {list(raw.keys())})")
        else:
            jobs = raw

        print(f"✅ Success! Found {len(jobs)} job(s).\n")
        for job in jobs[:3]:
            print(f"  • {job.get('job_title')} @ {job.get('employer_name')}")
        if len(jobs) > 3:
            print(f"  ...and {len(jobs) - 3} more.")

        if not jobs:
            print("\nFull raw response for debugging:")
            print(resp.text[:1500])
    elif resp.status_code == 403:
        print("❌ 403 Forbidden — you're likely NOT subscribed to JSearch yet.")
        print("   Go subscribe here: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch")
    elif resp.status_code == 429:
        print("❌ 429 Too Many Requests — you've hit your free-tier quota for this period.")
    else:
        print(f"❌ Unexpected response:\n{resp.text[:500]}")


if __name__ == "__main__":
    main()
