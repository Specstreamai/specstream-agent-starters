// SpecStream with plain fetch: fast search, page extraction, and the Google Custom Search drop-in.
// Works in Node 18+, Bun, Deno, edge runtimes, and inside any tool definition (Mastra, LangChain.js, your own).
//
//   export SPECSTREAM_API_KEY=...
//   node --experimental-strip-types fetch.ts      (Node 22.6+; or: npx tsx fetch.ts)

const API = "https://api.specstream.ai";
const key = (): string => process.env.SPECSTREAM_API_KEY ?? "";

export type Source = { url: string; title: string; snippet: string };
export type Page = { url: string; status: string; title?: string; text?: string };

/** One fast web search. 1 USD per 1,000 calls of up to 10 results. */
export async function search(q: string, num = 10): Promise<Source[]> {
  const qs = new URLSearchParams({ q, num: String(num), speed: "fast" });
  const r = await fetch(`${API}/v1/web-search?${qs}`, { headers: { Authorization: `Bearer ${key()}` } });
  if (!r.ok) throw new Error(`search ${r.status}: ${await r.text()}`);
  return (await r.json()).data.sources ?? [];
}

/** Main text of up to 20 pages or documents. 0.80 USD per 1,000 pages; a page with no text is free. */
export async function extract(urls: string[], format: "markdown" | "text" | "html" = "markdown"): Promise<Page[]> {
  const r = await fetch(`${API}/v1/extract`, {
    method: "POST",
    headers: { Authorization: `Bearer ${key()}`, "Content-Type": "application/json" },
    body: JSON.stringify({ urls, format }),
  });
  if (!r.ok) throw new Error(`extract ${r.status}: ${await r.text()}`);
  return (await r.json()).data.results;
}

/** Google Custom Search JSON API drop-in: same path, same reply shape, new base address. */
export async function googleCse(q: string, num = 10, start = 1): Promise<{ title: string; link: string; snippet: string }[]> {
  const qs = new URLSearchParams({ key: key(), q, num: String(num), start: String(start) });
  const r = await fetch(`${API}/customsearch/v1?${qs}`);
  if (!r.ok) throw new Error(`customsearch ${r.status}: ${await r.text()}`);
  return (await r.json()).items ?? [];
}

if (process.argv[1]?.endsWith("fetch.ts")) {
  const sources = await search("Who founded Stripe?");
  for (const s of sources.slice(0, 3)) console.log(s.title, s.url);

  const [page] = await extract([sources[0].url]);
  console.log(page.status, (page.text ?? "").slice(0, 300));

  for (const item of (await googleCse("Who founded Stripe?")).slice(0, 3)) console.log(item.title, item.link);
}
