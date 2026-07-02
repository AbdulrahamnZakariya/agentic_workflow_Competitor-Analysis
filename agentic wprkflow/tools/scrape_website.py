"""
scrape_website.py
-----------------
Scrapes key pages from a competitor's website.
Reads competitors from .tmp/competitors_list.json
Output: .tmp/scraped_{domain}.json per competitor

Usage:
  python tools/scrape_website.py
  python tools/scrape_website.py --domain example.com
"""

import os
import json
import time
import argparse
import requests
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

TMP_DIR = ".tmp"
COMPETITORS_PATH = os.path.join(TMP_DIR, "competitors_list.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "ar,en;q=0.9",
}

TARGET_PATHS = ["/", "/pricing", "/price", "/plans", "/features", "/about", "/ar", "/about-us", "/services"]


def clean_text(element):
    # type: (any) -> str
    """Extract clean text from a BeautifulSoup element."""
    if element is None:
        return ""
    for tag in element(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return " ".join(element.get_text(separator=" ").split())[:3000]


def scrape_page(url):
    # type: (str) -> Dict
    """Scrape a single page and return structured data."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        if response.status_code != 200:
            return {"url": url, "status": response.status_code, "content": ""}

        soup = BeautifulSoup(response.text, "lxml")

        title = soup.title.string.strip() if soup.title else ""
        meta_desc = ""
        meta_tag = soup.find("meta", attrs={"name": "description"})
        if meta_tag:
            meta_desc = meta_tag.get("content", "")

        main = soup.find("main") or soup.find("article") or soup.find("body")
        content = clean_text(main)

        # Extract pricing if present
        pricing_keywords = ["pricing", "price", "$", "USD", "ريال", "دينار", "جنيه", "درهم", "/month", "/year", "شهري", "سنوي"]
        has_pricing = any(kw.lower() in response.text.lower() for kw in pricing_keywords)

        return {
            "url": url,
            "status": 200,
            "title": title,
            "meta_description": meta_desc,
            "content": content,
            "has_pricing_indicators": has_pricing,
        }
    except requests.RequestException as e:
        return {"url": url, "status": "error", "error": str(e), "content": ""}


def scrape_competitor(competitor):
    # type: (Dict) -> Dict
    """Scrape all target pages for one competitor."""
    website = competitor.get("website", "")
    domain = competitor.get("domain", "")

    if not website:
        return {**competitor, "pages": [], "scrape_status": "no_website"}

    base_url = website.rstrip("/")
    pages = []

    for path in TARGET_PATHS:
        url = urljoin(base_url, path)
        result = scrape_page(url)
        if result.get("status") == 200:
            pages.append(result)
        time.sleep(0.5)

    return {
        **competitor,
        "pages": pages,
        "pages_scraped": len(pages),
        "scrape_status": "done" if pages else "failed",
    }


def main():
    parser = argparse.ArgumentParser(description="Scrape competitor websites")
    parser.add_argument("--domain", type=str, default="", help="Scrape only this specific domain")
    args = parser.parse_args()

    if not os.path.exists(COMPETITORS_PATH):
        print(f"ERROR: {COMPETITORS_PATH} not found. Run search_competitors.py first.")
        exit(1)

    with open(COMPETITORS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    competitors = data.get("competitors", [])

    if args.domain:
        competitors = [c for c in competitors if args.domain in c.get("domain", "")]
        if not competitors:
            print(f"ERROR: No competitor found with domain: {args.domain}")
            exit(1)

    os.makedirs(TMP_DIR, exist_ok=True)

    for competitor in competitors:
        domain = competitor.get("domain", "unknown")
        print(f"\nScraping: {competitor['name']} ({domain})")

        result = scrape_competitor(competitor)

        safe_domain = domain.replace(".", "_").replace("/", "_")
        output_path = os.path.join(TMP_DIR, f"scraped_{safe_domain}.json")

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"  Scraped {result['pages_scraped']} pages → {output_path}")


if __name__ == "__main__":
    main()
