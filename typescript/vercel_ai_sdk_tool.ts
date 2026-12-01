// SpecStream search and page reading as Vercel AI SDK tools (AI SDK 5 or later).
//
//   npm i ai zod @ai-sdk/openai
//   export OPENAI_API_KEY=... SPECSTREAM_API_KEY=... AGENT_MODEL=<an OpenAI model id>
//   npx tsx vercel_ai_sdk_tool.ts

import { generateText, stepCountIs, tool } from "ai";
import { openai } from "@ai-sdk/openai";
import { z } from "zod";

const API = "https://api.specstream.ai";
const headers = (): Record<string, string> => ({
  Authorization: `Bearer ${process.env.SPECSTREAM_API_KEY ?? ""}`,
  "Content-Type": "application/json",
});

export const webSearch = tool({
  description: "Search the live web. Returns up to 10 results with title, url and snippet.",
  inputSchema: z.object({ query: z.string().describe("The question, in everyday words.") }),
  execute: async ({ query }) => {
    const qs = new URLSearchParams({ q: query, speed: "fast" });
    const r = await fetch(`${API}/v1/web-search?${qs}`, { headers: headers() });
    if (!r.ok) throw new Error(`search ${r.status}`);
    const sources: { title: string; url: string; snippet: string }[] = (await r.json()).data.sources ?? [];
    return sources.map(({ title, url, snippet }) => ({ title, url, snippet }));
  },
});

export const readPages = tool({
  description: "Read the main text of up to 20 web pages or documents (PDF, Word, Excel) as Markdown.",
  inputSchema: z.object({ urls: z.array(z.string().url()).min(1).max(20) }),
  execute: async ({ urls }) => {
    const r = await fetch(`${API}/v1/extract`, {
      method: "POST",
      headers: headers(),
      body: JSON.stringify({ urls, format: "markdown" }),
    });
    if (!r.ok) throw new Error(`extract ${r.status}`);
    const results: { url: string; status: string; title?: string; text?: string }[] = (await r.json()).data.results;
    return results.map((p) => ({ url: p.url, status: p.status, title: p.title, text: (p.text ?? "").slice(0, 20000) }));
  },
});

if (process.argv[1]?.endsWith("vercel_ai_sdk_tool.ts")) {
  const modelId = process.env.AGENT_MODEL;
  if (!modelId) throw new Error("Set AGENT_MODEL to an OpenAI model id");
  const { text } = await generateText({
    model: openai(modelId),
    tools: { webSearch, readPages },
    stopWhen: stepCountIs(6),
    prompt: "What changed in the latest stable Python release? Cite the URL of every fact.",
  });
  console.log(text);
}
