"""SpecStream search and page reading as OpenAI Agents SDK tools.

    pip install openai-agents requests
    export OPENAI_API_KEY=... SPECSTREAM_API_KEY=...
    python openai_agents_tool.py
"""
import json
import os

import requests
from agents import Agent, Runner, function_tool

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


@function_tool
def web_search(query: str) -> str:
    """Search the live web. Returns up to 10 results as JSON with title, url and snippet."""
    return _search(query)


@function_tool
def read_pages(urls: list[str]) -> str:
    """Read the main text of up to 20 web pages or documents (PDF, Word, Excel) as Markdown."""
    return _extract(urls)


agent = Agent(
    name="Researcher",
    instructions="Answer from the live web. Search first, read the best pages, and cite the URL of every fact.",
    tools=[web_search, read_pages],
)

if __name__ == "__main__":
    result = Runner.run_sync(agent, "What changed in the latest stable Python release?")
    print(result.final_output)
