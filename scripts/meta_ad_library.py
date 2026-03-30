#!/usr/bin/env python3
"""
Meta Ad Library scraper using Playwright.

Searches the public Meta Ad Library (no login required) for a given advertiser
name or keyword and extracts ad copy, status, and metadata.

Usage:
    python3 meta_ad_library.py --query "imaccelerator" --country US
    python3 meta_ad_library.py --query "halal business" --country GB --limit 20

Output: JSON array of ad objects to stdout.
"""

import argparse
import json
import re
import sys
import time
from playwright.sync_api import sync_playwright


AD_LIBRARY_BASE = "https://www.facebook.com/ads/library/"
CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

# Text that marks the start of actual ad cards (after the UI chrome)
RESULTS_MARKER = re.compile(r"~[\d,]+\s+results")
# Text that marks a new card boundary
CARD_STATUS = re.compile(r"^(Active|Inactive)$")
LIBRARY_ID = re.compile(r"Library ID:\s*(\d+)")
DATE_RANGE = re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d+,?\s+\d{4}")
AD_COUNT = re.compile(r"(\d+)\s+ad(?:s)?\s+use this creative and text")
DISABLED_MSG = "This ad was run by an account or Page we later disabled"


def build_url(query: str, country: str) -> str:
    from urllib.parse import urlencode
    params = {
        "active_status": "all",
        "ad_type": "all",
        "country": country.upper(),
        "q": query,
        "search_type": "keyword_unordered",
        "media_type": "all",
    }
    return f"{AD_LIBRARY_BASE}?{urlencode(params)}"


def parse_ads_from_text(raw_text: str, limit: int) -> list[dict]:
    """
    Parse ad cards from page body text.

    The Ad Library body text has a predictable structure after the results marker:
      Active/Inactive
      Library ID: XXXXX
      Date - Date
      Platforms
      N ads use this creative and text
      See summary details
      Advertiser Name
      Sponsored
      [ad copy lines...]
      [next card starts...]
    """
    # Find where results start
    match = RESULTS_MARKER.search(raw_text)
    if not match:
        return []

    results_count_str = match.group(0)
    text = raw_text[match.end():]

    # Split into lines and process
    lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in lines if l]  # remove blanks

    ads = []
    current: dict | None = None
    copy_lines: list[str] = []
    after_sponsored = False
    skip_next = False

    # UI noise lines to ignore ("Sponsored" intentionally excluded — handled separately)
    noise = {
        "See summary details", "Open Dropdown", "Filters", "Sort", "Sort by",
        "Platforms", "EU transparency", "These results include ads that match your keyword search.",
        "These results include ads that match your advertiser search.",
        "Log in", "Ad Library", "Ad Library Report", "Ad Library API", "Branded Content",
        "System status", "Subscribe to email updates", "FAQ", "About ads and data use",
        "Privacy", "Terms", "Cookies", "Meta",
    }

    def save_current():
        nonlocal current, copy_lines, after_sponsored
        if current:
            body = " ".join(copy_lines).strip()
            if body and DISABLED_MSG not in body:
                current["body"] = body
                ads.append(current)
            elif not body:
                current["body"] = ""
                current["note"] = "Ad creative removed (policy violation)"
                ads.append(current)
        current = None
        copy_lines = []
        after_sponsored = False

    i = 0
    while i < len(lines) and len(ads) < limit:
        line = lines[i]

        # New card starts with Active/Inactive
        if CARD_STATUS.match(line):
            save_current()
            current = {"status": line}
            after_sponsored = False
            copy_lines = []
            i += 1
            continue

        if current is None:
            i += 1
            continue

        # Library ID
        if lid := LIBRARY_ID.search(line):
            current["library_id"] = lid.group(1)
            i += 1
            continue

        # Date range (look for two consecutive date-like lines → range)
        if DATE_RANGE.search(line) and "library_id" in current:
            dates = re.findall(r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^–\-]*\d{4}", line)
            if dates:
                current["dates"] = " - ".join(dates)
            elif "dates" not in current:
                current["dates"] = line
            i += 1
            continue

        # Ad count
        if ac := AD_COUNT.search(line):
            current["ad_variants"] = int(ac.group(1))
            i += 1
            continue

        # Skip noise
        if line in noise or re.match(r"^Meta ©", line):
            i += 1
            continue

        # "Sponsored" marks that the next lines are copy
        if line == "Sponsored":
            after_sponsored = True
            i += 1
            continue

        # Advertiser name comes just before "Sponsored"
        if not after_sponsored and "advertiser" not in current:
            # Check if next non-empty line is "Sponsored"
            j = i + 1
            while j < len(lines) and not lines[j]:
                j += 1
            if j < len(lines) and lines[j] == "Sponsored":
                current["advertiser"] = line
                i += 1
                continue

        # Collect ad copy after "Sponsored"
        if after_sponsored:
            if DISABLED_MSG in line:
                current["note"] = "Ad creative removed (policy violation)"
                after_sponsored = False
            elif line not in noise and len(line) > 2:
                copy_lines.append(line)

        i += 1

    save_current()  # save last card
    return ads[:limit]


def scrape(query: str, country: str, limit: int, headless: bool) -> list[dict]:
    url = build_url(query, country)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        )
        context = browser.new_context(
            user_agent=CHROME_UA,
            viewport={"width": 1280, "height": 900},
            locale="en-US",
        )
        page = context.new_page()
        page.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(4)

            body = page.evaluate("() => document.body.innerText")

            if "No ads match" in body:
                return [{"info": f"No ads found for '{query}' in {country}."}]

            if not RESULTS_MARKER.search(body):
                return [{"info": "Results marker not found — page may not have loaded fully."}]

            # Scroll to load more results
            for _ in range(max(1, limit // 6)):
                page.evaluate("window.scrollBy(0, 1400)")
                time.sleep(1.5)

            body = page.evaluate("() => document.body.innerText")
            ads = parse_ads_from_text(body, limit)

        except Exception as e:
            browser.close()
            raise e

        browser.close()
        return ads


def main():
    parser = argparse.ArgumentParser(description="Scrape Meta Ad Library")
    parser.add_argument("--query", required=True, help="Advertiser name or keyword")
    parser.add_argument("--country", default="US", help="Country code (default: US)")
    parser.add_argument("--limit", type=int, default=20, help="Max ads to return (default: 20)")
    parser.add_argument("--no-headless", action="store_true", help="Show browser window (debug)")
    args = parser.parse_args()

    try:
        ads = scrape(
            query=args.query,
            country=args.country,
            limit=args.limit,
            headless=not args.no_headless,
        )
        print(json.dumps(ads, indent=2, ensure_ascii=False))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
