import os
import re
import json
import time
import hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import quote_plus
import requests
from bs4 import BeautifulSoup

IST = ZoneInfo("Asia/Kolkata")
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "seen.json"

# Search-engine discovery is used as a lightweight, free starting point.
# It is not a guaranteed real-time feed from the ticketing platforms.
QUERIES = [
    'Avengers Doomsday Chennai "2D" showtimes',
    'site:in.bookmyshow.com Chennai "Avengers Doomsday" "2D"',
    'site:district.in Chennai "Avengers Doomsday" "2D"',
    'site: PVR INOX Chennai "Avengers Doomsday" "2D"',
    'site:ticketnew.com Chennai "Avengers Doomsday" "2D"',
    '"Avengers: Doomsday" Chennai "2D" tickets',
    '"Avengers Doomsday" Chennai "2D" cinema December 17 2026',
]

TIME_RE = re.compile(
    r'\b(?:[01]?\d|2[0-3])(?::[0-5]\d)?\s?(?:AM|PM)\b'
    r'|\b(?:[01]?\d|2[0-3]):[0-5]\d\b',
    re.I
)
DATE_RE = re.compile(
    r'\b(?:17\s?[-/ ]\s?Dec(?:ember)?(?:\s?[-, ]?\s?2026)?|'
    r'Dec(?:ember)?\s?17(?:,?\s?2026)?)\b',
    re.I
)

def load_seen():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()

def save_seen(seen):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, indent=2)

def telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": message, "disable_web_page_preview": False},
        timeout=20
    )
    response.raise_for_status()

def search_duckduckgo(query):
    url = "https://html.duckduckgo.com/html/?q=" + quote_plus(query)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; ChennaiDoomsdayTracker/1.0)"}
    response = requests.get(url, headers=headers, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for item in soup.select(".result"):
        link = item.select_one(".result__a")
        snippet = item.select_one(".result__snippet")
        if not link:
            continue
        title = link.get_text(" ", strip=True)
        href = link.get("href", "")
        summary = snippet.get_text(" ", strip=True) if snippet else ""
        results.append((title, summary, href))
    return results

def is_2d_candidate(title, summary):
    text = f"{title} {summary}"
    # Strict filter: explicit 2D required; any 3D mention disqualifies it.
    if not re.search(r'\b2D\b', text, re.I):
        return False
    if re.search(r'\b3D\b|IMAX|Infinity Vision', text, re.I):
        return False
    if not re.search(r'Avengers.{0,20}Doomsday|Doomsday.{0,20}Avengers', text, re.I):
        return False
    if not re.search(r'Chennai|Tamil Nadu', text, re.I):
        return False
    if not DATE_RE.search(text) or not TIME_RE.search(text):
        return False
    return True

def main():
    now = datetime.now(IST)
    if not (8 <= now.hour < 24):
        print("Outside the configured monitoring window (08:00–23:59 IST).")
        return

    seen = load_seen()
    found = 0
    for query in QUERIES:
        try:
            results = search_duckduckgo(query)
        except Exception as exc:
            print(f"Search failed for {query!r}: {exc}")
            continue

        for title, summary, url in results:
            if not is_2d_candidate(title, summary):
                continue
            fingerprint = hashlib.sha256(
                f"{title}|{summary}|{url}".encode("utf-8")
            ).hexdigest()
            if fingerprint in seen:
                continue

            message = (
                "🎬 DOOMSDAY — POSSIBLE CHENNAI 2D LISTING\n\n"
                f"Listing: {title}\n"
                f"Details: {summary}\n"
                f"Date detected: {DATE_RE.search(title + ' ' + summary).group(0)}\n"
                f"Time detected: {TIME_RE.search(title + ' ' + summary).group(0)}\n"
                f"Source: {url}\n\n"
                "Please open the source and verify the theatre, exact 2D format, "
                "date and bookable showtime. Search snippets alone cannot prove "
                "live seat availability."
            )
            telegram(message)
            seen.add(fingerprint)
            found += 1
            time.sleep(1)

    save_seen(seen)
    print(f"Finished at {now.isoformat()}; new candidate alerts: {found}")

if __name__ == "__main__":
    main()
