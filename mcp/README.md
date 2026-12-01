# MCP configs

One hosted server, Streamable HTTP: `https://api.specstream.ai/mcp`. Sign in with OAuth when the client offers it, or send your API key as a Bearer token as these files do.

| Client | File here | Where it goes |
|---|---|---|
| Claude Desktop | `claude-desktop.json` | `claude_desktop_config.json` (Settings, Developer, Edit Config) |
| Claude Code | `claude-code.mcp.json` | `.mcp.json` in the project root |
| Cursor | `cursor.mcp.json` | `.cursor/mcp.json` in the project, or `~/.cursor/mcp.json` |
| Windsurf | `windsurf.mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` |
| Cline | `cline_mcp_settings.json` | MCP Servers, Configure, `cline_mcp_settings.json` |
| Zed | `zed.settings.json` | `zed: open settings file`, merge `context_servers` |

Claude Code in one line:

```bash
claude mcp add --transport http specstream https://api.specstream.ai/mcp \
  --header "Authorization: Bearer $SPECSTREAM_API_KEY"
```

Only want search and page reading? Use `https://api.specstream.ai/mcp?tools=search`. It lists `search_web`, `read_pages`, `list_web_searches` and `get_web_search` and nothing else, which keeps the tool list small in the model's context. Other presets: `extract`, `research`, `browser`, `lists`.

The two tools most agents need:

- `search_web` with `{"q": "<the question>"}`
- `read_pages` with `{"urls": ["<url>", ...]}`
