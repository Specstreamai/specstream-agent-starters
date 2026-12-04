# SpecStream Agent Starters

Copy-paste templates that give an agent live web search and page reading in under a minute. One file per framework, no wrapper library, nothing to configure beyond one key.

[SpecStream](https://specstream.ai) is the live web data engine, first on [15 public web search and extraction benchmarks](https://github.com/Specstreamai/awesome-web-search-benchmarks).

- **Search API**: `GET /v1/web-search`, $1 per 1,000 searches on the fast tier (`speed=fast`), $5 per 1,000 on the default tier
- **Extract API**: `POST /v1/extract`, $0.80 per 1,000 pages, up to 20 URLs a call, PDF, Word and Excel included
- **Google Custom Search drop-in**: `GET /customsearch/v1`, same reply shape, change only the base address
- **Hosted MCP server**: `https://api.specstream.ai/mcp`, Streamable HTTP, OAuth or Bearer key
- **x402**: pay per call in USDC on Base with no account and no key, details at [specstream.ai/.well-known/x402](https://specstream.ai/.well-known/x402)
- **$2 of credit on sign-up, no card**: 2,000 fast searches, from [specstream.ai/signup](https://specstream.ai/signup)

## 30 seconds

Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace), then:

```bash
export SPECSTREAM_API_KEY=...

curl -G https://api.specstream.ai/v1/web-search \
  -H "Authorization: Bearer $SPECSTREAM_API_KEY" \
  --data-urlencode "q=Who founded Stripe?" \
  --data-urlencode "speed=fast"

curl https://api.specstream.ai/v1/extract \
  -H "Authorization: Bearer $SPECSTREAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://stripe.com/about"], "format": "markdown"}'
```

Search replies with `data.sources[]` (`url`, `title`, `snippet`), `data.price_usd` and `data.took_ms`. Extract replies with `data.results[]` (`url`, `status`, `title`, `text`).

## Pick your stack

| Stack | File |
|---|---|
| Claude Desktop, Claude Code, Cursor, Windsurf, Cline, Zed | [`mcp/`](mcp/) |
| OpenAI Agents SDK | [`python/openai_agents_tool.py`](python/openai_agents_tool.py) |
| LangChain | [`python/langchain_tool.py`](python/langchain_tool.py) |
| CrewAI | [`python/crewai_tool.py`](python/crewai_tool.py) |
| PydanticAI | [`python/pydantic_ai_tool.py`](python/pydantic_ai_tool.py) |
| LlamaIndex | [`python/llamaindex_tool.py`](python/llamaindex_tool.py) |
| Plain Python `requests` | [`python/raw_requests.py`](python/raw_requests.py) |
| Vercel AI SDK | [`typescript/vercel_ai_sdk_tool.ts`](typescript/vercel_ai_sdk_tool.ts) |
| Node `fetch`, Mastra, any TypeScript runtime | [`typescript/fetch.ts`](typescript/fetch.ts) |
| Autonomous agent paying in USDC (x402) | [`x402/agent.py`](x402/agent.py) |

Every file stands alone: copy it into your project and run it.

## Moving off Google Custom Search

Google ends its Custom Search JSON API on January 1, 2027. Change one line:

```diff
- https://www.googleapis.com/customsearch/v1?key=GOOGLE_KEY&cx=CX&q=...
+ https://api.specstream.ai/customsearch/v1?key=SPECSTREAM_KEY&q=...
```

The reply keeps Google's shape: `items[].title`, `link`, `snippet`, `displayLink`, `searchInformation.totalResults`, `queries.nextPage`. `cx` is accepted and ignored. Add `specstream_speed=fast` to name the fast tier, one search at $1 per 1,000.

The same works for Tavily (`https://api.specstream.ai/tavily`), Exa (`https://api.specstream.ai/exa`), Serper (`https://api.specstream.ai/serper`), Brave (`https://api.specstream.ai`, path `/res/v1/web/search`) and Bing v7 (`https://api.specstream.ai/v7.0/search`).

## Links

- Full API reference for agents: [specstream.ai/agents.md](https://specstream.ai/agents.md)
- Benchmarks and raw results: [specstream.ai/benchmarks](https://specstream.ai/benchmarks), indexed in [awesome-web-search-benchmarks](https://github.com/Specstreamai/awesome-web-search-benchmarks)
- Head-to-head comparisons, 15 of them: [specstream.ai/vs](https://specstream.ai/vs)
- Google Custom Search migration, 15 stack guides: [specstream.ai/migrate/google-cse](https://specstream.ai/migrate/google-cse)
- Live datasets on Hugging Face and Kaggle: [huggingface.co/SpecStreamAI](https://huggingface.co/SpecStreamAI) and [kaggle.com/specstream/datasets](https://www.kaggle.com/specstream/datasets)
- Cost calculator: [specstream.ai/tools/ai-search-api-cost-calculator](https://specstream.ai/tools/ai-search-api-cost-calculator)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
