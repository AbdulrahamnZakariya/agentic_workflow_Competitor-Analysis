"""
search_competitors.py
---------------------
Uses Serper API to discover competitors based on company profile.
Output: .tmp/competitors_list.json

Usage:
  python tools/search_competitors.py
  python tools/search_competitors.py --extra "اسم منافس اضافي,اسم منافس ثاني"
"""

import os
import json
import argparse
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
TMP_DIR = ".tmp"
COMPANY_PROFILE_PATH = os.path.join(TMP_DIR, "company_profile.json")
OUTPUT_PATH = os.path.join(TMP_DIR, "competitors_list.json")


def serper_search(query, num=10):
    # type: (str, int) -> List[Dict]
    """Run a Google search via Serper and return organic results."""
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
    payload = {"q": query, "num": num, "gl": "jo", "hl": "ar"}

    response = requests.post(url, headers=headers, json=payload, timeout=15)
    response.raise_for_status()

    data = response.json()
    return data.get("organic", [])


def extract_competitor(result):
    # type: (Dict) -> Optional[Dict]
    """Extract competitor info from a search result, skip irrelevant results."""
    title = result.get("title", "")
    link = result.get("link", "")
    snippet = result.get("snippet", "")

    skip_domains = ["youtube.com", "facebook.com", "twitter.com", "x.com",
                    "reddit.com", "quora.com", "wikipedia.org", "linkedin.com",
                    "instagram.com", "tiktok.com", "google.com", "amazon.com"]

    for domain in skip_domains:
        if domain in link:
            return None

    domain = link.split("/")[2] if "//" in link else link
    return {"name": title, "website": link, "domain": domain, "description": snippet, "source_query": ""}


def build_queries(profile):
    # type: (Dict) -> List[str]
    """Build search queries based on company profile."""
    return [
        "تعليم الذكاء الاصطناعي بالعربي موقع",
        "كورس ذكاء اصطناعي عربي أونلاين",
        "منصة تعليم AI عربية",
        "Arabic AI education platform",
        "تدريب الذكاء الاصطناعي للشركات العربية",
        "أتمتة الأعمال بالذكاء الاصطناعي عربي",
        "AI content creator Arabic YouTube",
        "دورة تعليم أدوات الذكاء الاصطناعي",
        "منافسين تقني واعي تعليم AI عربي",
    ]


def deduplicate(competitors):
    # type: (List[Dict]) -> List[Dict]
    """Remove duplicate competitors by domain."""
    seen = set()
    unique = []
    for c in competitors:
        if c["domain"] not in seen:
            seen.add(c["domain"])
            unique.append(c)
    return unique


def main():
    parser = argparse.ArgumentParser(description="Search for competitors using Serper API")
    parser.add_argument("--extra", type=str, default="", help="Comma-separated list of extra competitor names to add manually")
    args = parser.parse_args()

    if not SERPER_API_KEY:
        print("ERROR: SERPER_API_KEY not found in .env")
        exit(1)

    if not os.path.exists(COMPANY_PROFILE_PATH):
        print(f"ERROR: Company profile not found at {COMPANY_PROFILE_PATH}")
        exit(1)

    with open(COMPANY_PROFILE_PATH, "r", encoding="utf-8") as f:
        profile = json.load(f)

    print(f"Searching competitors for: {profile['name']}")

    queries = build_queries(profile)
    all_competitors = []

    for query in queries:
        print(f"  Searching: {query}")
        try:
            results = serper_search(query, num=5)
            for result in results:
                competitor = extract_competitor(result)
                if competitor:
                    competitor["source_query"] = query
                    all_competitors.append(competitor)
        except requests.RequestException as e:
            print(f"  WARNING: Search failed for '{query}': {e}")

    # Add manually specified competitors
    if args.extra:
        for name in args.extra.split(","):
            name = name.strip()
            if name:
                all_competitors.append({
                    "name": name,
                    "website": "",
                    "domain": name.lower().replace(" ", "_"),
                    "description": "منافس مضاف يدوياً",
                    "source_query": "manual"
                })

    competitors = deduplicate(all_competitors)

    os.makedirs(TMP_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump({"competitors": competitors, "total": len(competitors)}, f, ensure_ascii=False, indent=2)

    print(f"\nFound {len(competitors)} unique competitors → saved to {OUTPUT_PATH}")
    for c in competitors:
        print(f"  - {c['name']} ({c['domain']})")


if __name__ == "__main__":
    main()
