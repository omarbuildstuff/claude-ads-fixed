"""
save_fb_session.py — One-time Facebook login to persist auth state.

Usage:
    python3 ads/scripts/save_fb_session.py

Opens a real Chromium browser. Log into facebook.com normally.
Once you see your feed, press Enter in the terminal.
The session is saved to ads/scripts/fb_auth.json for headless reuse.
"""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

AUTH_FILE = Path(__file__).parent / "fb_auth.json"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=100)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()
        page.goto("https://www.facebook.com/login")
        print("\n>>> Log into Facebook in the browser window that just opened.")
        print(">>> Once you can see your News Feed, come back here and press Enter.")
        input("Press Enter when logged in... ")
        context.storage_state(path=str(AUTH_FILE))
        browser.close()

    print(f"\n✓ Session saved to {AUTH_FILE}")
    print("  Run meta_ad_library.py to scrape the Ad Library.")


if __name__ == "__main__":
    main()
