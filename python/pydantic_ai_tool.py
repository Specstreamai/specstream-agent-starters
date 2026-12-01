"""SpecStream search and page reading as PydanticAI tools.

    pip install pydantic-ai requests
    export OPENAI_API_KEY=... SPECSTREAM_API_KEY=...
    python pydantic_ai_tool.py

Set AGENT_MODEL to any model string PydanticAI accepts.
"""
import json
import os

import requests
from pydantic_ai import Agent

API = "https://api.specstream.ai"


def _headers() -> dict:
    return {"Authorization": "Bearer " + os.environ["SPECSTREAM_API_KEY"]}


def _search(query: str, num: int = 10) -> str:
    r = requests.get(API + "/v1/web-search", params={"q": query, "num": num, "speed": "fast"}, headers=_headers(), timeout=30)
    r.raise_for_status()
    sources = r.json()["data"].get("sources", [])
    return json.dumps([{"title": s.get("title"), "url": s.get("url"), "snippet": s.get("snippet")} for s in sources])


def _extract(urls: list[str]) -> str:
    r = requests.post(API + "/v1/extract", json={"urls": urls[:20], "format": "markdown"}, headers=_headers(), timeout=60)
    r.raise_for_status()
    results = r.json()["data"]["results"]
    return json.dumps([{"url": p.get("url"), "status": p.get("status"), "title": p.get("title"), "text": (p.get("text") or "")[:20000]} for p in results])


agent = Agent(
    os.environ.get("AGENT_MODEL", "openai:gpt-4o-mini"),
    system_prompt="Answer from the live web. Search first, read the best pages, and cite the URL of every fact.",
)


@agent.tool_plain
def web_search(query: str) -> str:
    """Search the live web. Returns up to 10 results as JSON with title, url and snippet."""
    return _search(query)


@agent.tool_plain
def read_pages(urls: list[str]) -> str:
    """Read the main text of up to 20 web pages or documents (PDF, Word, Excel) as Markdown."""
    return _extract(urls)


if __name__ == "__main__":
    print(agent.run_sync("What changed in the latest stable Python release?").output)
