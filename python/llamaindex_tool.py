"""SpecStream search and page reading as LlamaIndex tools.

    pip install llama-index-core requests
    export SPECSTREAM_API_KEY=...
    python llamaindex_tool.py

Pass `tools` to any LlamaIndex agent, for example `FunctionAgent(tools=tools, llm=llm)`.
"""
import json
import os

import requests
from llama_index.core.tools import FunctionTool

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


def web_search(query: str) -> str:
    """Search the live web. Returns up to 10 results as JSON with title, url and snippet."""
    return _search(query)


def read_pages(urls: list[str]) -> str:
    """Read the main text of up to 20 web pages or documents (PDF, Word, Excel) as Markdown."""
    return _extract(urls)


tools = [FunctionTool.from_defaults(fn=web_search), FunctionTool.from_defaults(fn=read_pages)]

if __name__ == "__main__":
    print(tools[0].call(query="Who founded Stripe?"))
