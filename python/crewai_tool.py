"""SpecStream search and page reading as CrewAI tools.

    pip install crewai requests
    export OPENAI_API_KEY=... SPECSTREAM_API_KEY=...
    python crewai_tool.py
"""
import json
import os
from typing import Type

import requests
from crewai import Agent, Crew, Task
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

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


class SearchInput(BaseModel):
    query: str = Field(..., description="The question, in everyday words.")


class ReadInput(BaseModel):
    urls: list[str] = Field(..., description="1 to 20 http or https URLs.")


class SpecStreamSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the live web. Returns up to 10 results as JSON with title, url and snippet."
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str) -> str:
        return _search(query)


class SpecStreamReadTool(BaseTool):
    name: str = "read_pages"
    description: str = "Read the main text of up to 20 web pages or documents as Markdown."
    args_schema: Type[BaseModel] = ReadInput

    def _run(self, urls: list[str]) -> str:
        return _extract(urls)


if __name__ == "__main__":
    researcher = Agent(
        role="Web researcher",
        goal="Answer from the live web and cite the URL of every fact.",
        backstory="You search first, then read the best pages.",
        tools=[SpecStreamSearchTool(), SpecStreamReadTool()],
    )
    task = Task(
        description="What changed in the latest stable Python release?",
        expected_output="A short answer with source URLs.",
        agent=researcher,
    )
    print(Crew(agents=[researcher], tasks=[task]).kickoff())
