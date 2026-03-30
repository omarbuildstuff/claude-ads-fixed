"""
meta_ad_library.py — Scrape Meta Ad Library with saved Facebook session.

Usage:
    python3 ads/scripts/meta_ad_library.py --query "Muslim Marketing Mastery"
    python3 ads/scripts/meta_ad_library.py --query "halal business" --country US --limit 50
    python3 ads/scripts/meta_ad_library.py --query "imaccelerator" --output results.json

Requires: fb_auth.json — run save_fb_session.py once to generate it.

Output JSON schema per ad:
    advertiser   str  — page / brand name
    status       str  — "active" | "inactive"
    dates        str  — "Started running on [date]"
    ad_variants  int  — number of creative versions
    body         str  — full ad copy text
    note         str  — policy removal reason or extra context
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

AUTH_FILE = Path(__file__).parent / "fb_auth.json"
AD_LIB_URL = "https://www.facebook.com/ads/library/"

_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# JS runs in the browser context to extract ad cards.
# Anchors on the stable "Started running on" text, then walks up to find the card root.
_EXTRACT_JS = """
() => {
    const ads = [];

    // Find all leaf nodes containing "Started running on" — one per ad card.
    const dateNodes = Array.from(document.querySelectorAll('span, div'))
        .filter(el => el.childElementCount === 0 && /Started running on/i.test(el.textContent));

    function getCardRoot(el) {
        let node = el;
        for (let i = 0; i < 8; i++) {
            if (!node.parentElement) break;
            node = node.parentElement;
            const rect = node.getBoundingClientRect();
            // Card root: tall enough to contain a full ad, has links inside
            if (rect.height > 180 && node.querySelectorAll('a').length > 0) return node;
        }
        return el.closest('[role="article"]') || el.parentElement;
    }

    const seen = new Set();

    for (const dateNode of dateNodes) {
        const card = getCardRoot(dateNode);
        const text = card.innerText || '';
        const key = text.slice(0, 80);
        if (seen.has(key)) continue;
        seen.add(key);

        // Advertiser: first link text (usually the page name)
        let advertiser = '';
        const firstLink = card.querySelector('a[href*="facebook.com"], a[href^="/"]');
        if (firstLink) advertiser = firstLink.innerText.trim().split('\\n')[0];
        if (!advertiser) {
            const bold = card.querySelector('strong, b, h1, h2, h3');
            if (bold) advertiser = bold.innerText.trim();
        }

        // Status
        const status = /\\bActive\\b/i.test(text) ? 'active' : 'inactive';

        // Start date
        const dateMatch = text.match(/Started running on ([^\\n]+)/i);
        const dates = dateMatch ? dateMatch[1].trim() : '';

        // Creative variants
        const variantMatch = text.match(/(\\d+)\\s+versions? of this ad/i) ||
                             text.match(/This ad has (\\d+) version/i);
        const ad_variants = variantMatch ? parseInt(variantMatch[1]) : 1;

        // Ad body: longest leaf-node text that isn't metadata
        const metaRe = /^(Active|Inactive|Started running on|Sponsored|\\d+ version|See ad details|About this ad|Ad details)/i;
        const candidates = Array.from(card.querySelectorAll('span, p, div'))
            .filter(el => el.childElementCount === 0)
            .map(el => el.innerText.trim())
            .filter(t => t.length > 40 && !metaRe.test(t));
        const body = candidates.sort((a, b) => b.length - a.length)[0] || '';

        // Policy / removal note
        let note = '';
        const noteMatch = text.match(/(Removed[^\\n]+)/i) || text.match(/(Taken down[^\\n]+)/i);
        if (noteMatch) note = noteMatch[1].trim();

        if (advertiser || body) {
            ads.push({ advertiser, status, dates, ad_variants, body, note });
        }
    }

    return ads;
}
"""


def _build_url(query: str, country: str) -> str:
    return (
        f"{AD_LIB_URL}?active_status=all&ad_type=all"
        f"&country={country}&q={quote_plus(query)}"
        f"&search_type=keyword_unordered&media_type=all"
    )


def scrape(query: str, country: str = "ALL", limit: int = 20, headless: bool = True) -> list:
    if not AUTH_FILE.exists():
        sys.exit(
            f"[error] {AUTH_FILE} not found.\n"
            "        Run save_fb_session.py first to authenticate."
        )

    url = _build_url(query, country)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"],
        )
        context = browser.new_context(
            storage_state=str(AUTH_FILE),
            viewport={"width": 1280, "height": 900},
            user_agent=_USER_AGENT,
        )
        # Suppress the webdriver flag that triggers bot detection
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        page = context.new_page()

        print(f"[*] {url}", file=sys.stderr)
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30_000)
        except PWTimeout:
            print("[warn] Page load timed out — continuing with partial content", file=sys.stderr)

        try:
            page.wait_for_selector('[role="main"]', timeout=15_000)
        except PWTimeout:
            pass
        time.sleep(3)  # let React fully hydrate

        results = []
        stall = 0
        prev_count = -1

        while len(results) < limit and stall < 5:
            batch = page.evaluate(_EXTRACT_JS)

            existing_keys = {r["body"][:80] for r in results}
            new_ads = [a for a in batch if a["body"][:80] not in existing_keys]
            results.extend(new_ads)

            print(f"[*] {len(results)} ads collected", file=sys.stderr)

            if len(results) == prev_count:
                stall += 1
            else:
                stall = 0
            prev_count = len(results)

            # Scroll to trigger lazy loading
            page.evaluate("window.scrollBy(0, document.body.scrollHeight * 0.6)")
            time.sleep(2.5)

            # Click load-more button if present
            for label in ("See more", "Load more", "Show more"):
                try:
                    btn = page.get_by_role("button", name=re.compile(label, re.I))
                    if btn.count():
                        btn.first.click()
                        time.sleep(2)
                        break
                except Exception:
                    pass

        browser.close()

    return results[:limit]


def main():
    ap = argparse.ArgumentParser(description="Scrape Meta Ad Library")
    ap.add_argument("--query", required=True, help="Advertiser name or keyword")
    ap.add_argument("--country", default="ALL", help="Country code: US, GB, AU, ALL (default)")
    ap.add_argument("--limit", type=int, default=20, help="Max ads to return (default 20)")
    ap.add_argument("--output", help="Write JSON to file instead of stdout")
    ap.add_argument("--no-headless", action="store_true", help="Show browser window (for debugging)")
    args = ap.parse_args()

    ads = scrape(args.query, args.country, args.limit, headless=not args.no_headless)

    payload = json.dumps(ads, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
        print(f"[✓] {len(ads)} ads → {args.output}", file=sys.stderr)
    else:
        print(payload)


if __name__ == "__main__":
    main()
