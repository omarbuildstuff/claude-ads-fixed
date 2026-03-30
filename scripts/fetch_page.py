#!/usr/bin/env python3
"""
Playwright-based page fetcher for JS-heavy websites (SPAs, React, Next.js).

Use when WebFetch returns empty or minimal content because the page renders
client-side. Works for landing pages, brand sites, competitor sites, etc.

Usage:
    python3 fetch_page.py --url https://example.com
    python3 fetch_page.py --url https://example.com --screenshot /tmp/page.png
    python3 fetch_page.py --url https://example.com --css  # also extract CSS

Output: JSON with page text, title, meta tags, and optional CSS/screenshot.
"""

import argparse
import json
import sys
import time
from playwright.sync_api import sync_playwright


CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


def fetch(url: str, screenshot_path: str | None, extract_css: bool) -> dict:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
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
            page.goto(url, wait_until="networkidle", timeout=30000)
        except Exception:
            # Fallback: domcontentloaded is enough for many SPAs
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=20000)
                time.sleep(3)
            except Exception as e:
                browser.close()
                return {"error": str(e), "url": url}

        time.sleep(1.5)  # let any deferred JS finish

        result = {"url": url}

        # Title
        result["title"] = page.title()

        # Full visible text
        result["text"] = page.evaluate("() => document.body.innerText").strip()

        # Meta tags (description, og:title, og:image, keywords)
        result["meta"] = page.evaluate("""
            () => {
                const get = (attr, val) => {
                    const el = document.querySelector(`meta[${attr}="${val}"]`);
                    return el ? el.getAttribute('content') : null;
                };
                return {
                    description: get('name', 'description'),
                    og_title: get('property', 'og:title'),
                    og_description: get('property', 'og:description'),
                    og_image: get('property', 'og:image'),
                    keywords: get('name', 'keywords'),
                };
            }
        """)

        # H1/H2 headings
        result["headings"] = page.evaluate("""
            () => ({
                h1: [...document.querySelectorAll('h1')].map(e => e.innerText.trim()).filter(Boolean),
                h2: [...document.querySelectorAll('h2')].map(e => e.innerText.trim()).filter(Boolean).slice(0, 8),
            })
        """)

        # CTA buttons
        result["ctas"] = page.evaluate("""
            () => [...document.querySelectorAll('a, button')]
                .map(e => e.innerText.trim())
                .filter(t => t.length > 0 && t.length < 60)
                .filter((v, i, a) => a.indexOf(v) === i)
                .slice(0, 15)
        """)

        # CSS (optional — useful for brand color/font extraction)
        if extract_css:
            result["css_inline"] = page.evaluate("""
                () => [...document.querySelectorAll('style')]
                    .map(s => s.innerText)
                    .join('\\n---\\n')
                    .substring(0, 8000)
            """)
            result["google_fonts"] = page.evaluate("""
                () => [...document.querySelectorAll('link[href*="fonts.googleapis.com"]')]
                    .map(l => l.href)
            """)

        # Screenshot (optional)
        if screenshot_path:
            page.screenshot(path=screenshot_path, full_page=False)
            result["screenshot"] = screenshot_path

        browser.close()
        return result


def main():
    parser = argparse.ArgumentParser(description="Render and extract content from any webpage")
    parser.add_argument("--url", required=True, help="URL to fetch")
    parser.add_argument("--screenshot", help="Save screenshot to this path (e.g. /tmp/page.png)")
    parser.add_argument("--css", action="store_true", help="Also extract inline CSS and Google Fonts")
    args = parser.parse_args()

    try:
        data = fetch(args.url, args.screenshot, args.css)
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
