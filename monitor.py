import sys
import time
import argparse
from datetime import datetime

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

URL = "https://shop.royalchallengers.com/ticket"
WAIT_STRING = "Tickets not available."
POLL_INTERVAL = 30  # seconds

GREEN = "\033[92m"
RESET = "\033[0m"
BOLD = "\033[1m"

ALERT_BANNER = f"""
{GREEN}{BOLD}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██████████   TICKETS MAY BE LIVE!   ██████████            ║
║                                                              ║
║   The phrase "{WAIT_STRING}" is GONE.        ║
║   >>> Open the site NOW: {URL}  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
{RESET}
"""


def check_tickets(context) -> bool:
    """
    Opens a brand-new page on every call so Chromium has no in-memory
    cached state from a previous check.
    Returns True if tickets are still unavailable, False if they might be live.
    """
    page = context.new_page()
    try:
        page.goto(URL, wait_until="networkidle", timeout=60_000)
        content = page.content()
        return WAIT_STRING in content
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description="RCB ticket availability monitor")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run a single check and exit (for verifying setup)",
    )
    args = parser.parse_args()

    print(f"Starting monitor for: {URL}")
    print(f"Watching for disappearance of: \"{WAIT_STRING}\"")
    if not args.test:
        print("Press Ctrl+C to stop.\n")
    else:
        print("TEST MODE: single check, then exit.\n")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
                # Force every request to bypass the browser's HTTP cache
                extra_http_headers={
                    "Cache-Control": "no-cache, no-store, must-revalidate",
                    "Pragma": "no-cache",
                },
            )

            while True:
                try:
                    still_waiting = check_tickets(context)
                except PlaywrightTimeoutError:
                    now = datetime.now().strftime("%H:%M:%S")
                    sys.stdout.write(f"\r[{now}] Page load timed out — retrying in {POLL_INTERVAL}s...")
                    sys.stdout.flush()
                    if args.test:
                        print("\n[TEST] Timeout occurred. Exiting test.")
                        break
                    time.sleep(POLL_INTERVAL)
                    continue

                if still_waiting:
                    now = datetime.now().strftime("%H:%M:%S")
                    sys.stdout.write(
                        f"\r[{now}] Still waiting — \"{WAIT_STRING}\" is present. "
                        f"Next check in {POLL_INTERVAL}s...   "
                    )
                    sys.stdout.flush()
                    if args.test:
                        print(f"\n[TEST] Page loaded OK. String found as expected. Monitor logic is working.")
                        break
                    time.sleep(POLL_INTERVAL)
                else:
                    # Ring the bell multiple times to grab attention
                    for _ in range(5):
                        sys.stdout.write("\a")
                    sys.stdout.flush()

                    print(ALERT_BANNER)
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    print(f"{GREEN}{BOLD}Alert triggered at: {now}{RESET}")
                    if args.test:
                        print("[TEST] String NOT found — alert path verified.")
                    break

            browser.close()

    except KeyboardInterrupt:
        print("\n\nMonitor stopped by user.")
        sys.exit(0)


if __name__ == "__main__":
    main()
