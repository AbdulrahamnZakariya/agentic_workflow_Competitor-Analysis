"""
get_reviews.py
--------------
Searches for reviews and social proof about competitors using Serper.
Looks for: Google reviews, YouTube comments mentions, Reddit, forums.
Output: .tmp/reviews_{domain}.json per competitor

Usage:
  python tools/get_reviews.py
  python tools/get_reviews.py --domain example.com
"""

import os
import json
import time
import argparse
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
TMP_DIR = ".tmp"
COMPETITORS_PATH = os.path.join(TMP_DIR, "competitors_list.json")


def serper_search(query, num=10):
    # type: (str, int) -> List[Dict]
    """Search via Serper API."""
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
    payload = {"q": query, "num": num, "gl": "jo", "hl": "ar"}

    response = requests.post(url, headers=headers, json=payload, timeout=15)
    response.raise_for_status()
    return response.json().get("organic", [])


def get_social_stats(query):
    # type: (str) -> List[Dict]
    """Search for social mentions and reviews."""
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
    payload = {"q": query, "num": 5}

    response = requests.post(url, headers=headers, json=payload, timeout=15)
    response.raise_for_status()
    return response.json().get("organic", [])


def search_reviews_for_competitor(competitor):
    # type: (Dict) -> Dict
    """Search for reviews, mentions, and social proof for one competitor."""
    name = competitor.get("name", "")
    domain = competitor.get("domain", "")
    website = competitor.get("website", "")

    print(f"  Getting reviews for: {name}")

    reviews_data = {
        "competitor_name": name,
        "competitor_domain": domain,
        "review_searches": [],
        "social_mentions": [],
        "youtube_mentions": [],
        "summary_snippets": [],
    }

    # Build search queries for reviews
    search_queries = [
        f'مراجعة "{name}" تعليم ذكاء اصطناعي',
        f'"{name}" review رأي',
        f'"{name}" سلبيات ايجابيات',
        f'site:youtube.com "{name}" AI تعليم',
        f'"{name}" تجربة شخصية',
    ]

    if domain and domain != name.lower().replace(" ", "_"):
        search_queries.append(f'site:{domain} reviews')

    for query in search_queries:
        try:
            results = serper_search(query, num=5)
            for r in results:
                snippet = r.get("snippet", "")
                link = r.get("link", "")
                title = r.get("title", "")

                entry = {"query": query, "title": title, "link": link, "snippet": snippet}

                if "youtube.com" in link:
                    reviews_data["youtube_mentions"].append(entry)
                else:
                    reviews_data["review_searches"].append(entry)

                if snippet:
                    reviews_data["summary_snippets"].append(snippet)

            time.sleep(0.5)
        except requests.RequestException as e:
            print(f"    WARNING: Search failed '{query}': {e}")

    reviews_data["total_snippets"] = len(reviews_data["summary_snippets"])
    return reviews_data


def main():
    parser = argparse.ArgumentParser(description="Get competitor reviews using Serper")
    parser.add_argument("--domain", type=str, default="", help="Get reviews for this specific domain only")
    args = parser.parse_args()

    if not SERPER_API_KEY:
        print("ERROR: SERPER_API_KEY not found in .env")
        exit(1)

    if not os.path.exists(COMPETITORS_PATH):
        print(f"ERROR: {COMPETITORS_PATH} not found. Run search_competitors.py first.")
        exit(1)

    with open(COMPETITORS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    competitors = data.get("competitors", [])

    if args.domain:
        competitors = [c for c in competitors if args.domain in c.get("domain", "")]

    os.makedirs(TMP_DIR, exist_ok=True)

    for competitor in competitors:
        domain = competitor.get("domain", "unknown")
        reviews = search_reviews_for_competitor(competitor)

        safe_domain = domain.replace(".", "_").replace("/", "_")
        output_path = os.path.join(TMP_DIR, f"reviews_{safe_domain}.json")

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(reviews, f, ensure_ascii=False, indent=2)

        print(f"  Found {reviews['total_snippets']} snippets → {output_path}")


if __name__ == "__main__":
    main()
