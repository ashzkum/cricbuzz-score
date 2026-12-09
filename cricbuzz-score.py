import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

URL = "https://www.cricbuzz.com/"

# Match cards on Cricbuzz are links to /live-cricket-scores/<id>/<teams>.
# VERIFY THIS in your browser console first:
#   document.querySelector('a[href*="/live-cricket-scores/"]')
SCORE_SELECTOR = 'a[href*="/live-cricket-scores/"]'

# Run headed by default. Use:  python cricbuzz_score.py --headless
HEADLESS = "--headless" in sys.argv

with sync_playwright() as p:
    browser = p.chromium.launch(headless=HEADLESS)
    page = browser.new_page(viewport={"width": 1366, "height": 900})
    page.goto(URL, wait_until="domcontentloaded")

    try:
        # Wait for the score element itself - no fixed sleep
        page.wait_for_selector(SCORE_SELECTOR, timeout=20000)
        text = page.locator(SCORE_SELECTOR).first.inner_text()
        # Turn the card's line breaks into one readable line
        score = " - ".join(line.strip() for line in text.splitlines() if line.strip())
        print(score)
    except PlaywrightTimeout:
        # No match live / selector not found: say so instead of crashing
        print("No live match found right now (score element did not appear).")

    page.screenshot(path="score.png")
    print("saved score.png")
    browser.close()