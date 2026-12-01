"""SpecStream with plain `requests`: fast search, page extraction, and the Google Custom Search drop-in.

    pip install requests
    export SPECSTREAM_API_KEY=...
    python raw_requests.py
"""
import os

import requests

API = "https://api.specstream.ai"
HEADERS = {"Authorization": "Bearer " + os.environ["SPECSTREAM_API_KEY"]}


def search(q: str, num: int = 10) -> dict:
    """One fast web search. 1 USD per 1,000 calls of up to 10 results."""
    r = requests.get(API + "/v1/web-search", params={"q": q, "num": num, "speed": "fast"}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["data"]  # sources[] with url, title, snippet; price_usd; took_ms


def extract(urls: list[str], fmt: str = "markdown") -> list[dict]:
    """Main text of up to 20 pages or documents. 0.80 USD per 1,000 pages; a page with no text is free."""
    r = requests.post(API + "/v1/extract", json={"urls": urls, "format": fmt}, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()["data"]["results"]  # url, status, title, text


def google_cse(q: str, num: int = 10, start: int = 1) -> dict:
    """Google Custom Search JSON API drop-in: same path, same reply shape, new base address."""
    r = requests.get(
        API + "/customsearch/v1",
        params={"key": os.environ["SPECSTREAM_API_KEY"], "q": q, "num": num, "start": start},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()  # items[] with title, link, snippet, displayLink


if __name__ == "__main__":
    data = search("Who founded Stripe?")
    for s in data["sources"][:3]:
        print(s["title"], s["url"])

    page = extract([data["sources"][0]["url"]])[0]
    print(page["status"], (page.get("text") or "")[:300])

    for item in google_cse("Who founded Stripe?")["items"][:3]:
        print(item["title"], item["link"])
