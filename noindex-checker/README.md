# IndexSentinel noindex checker (remote MCP server)

One read-only tool, `check_page_indexability`, that checks a live public page for problems that can keep it out of Google:

- `noindex` in the HTML, in the `X-Robots-Tag` response header, or added by JavaScript
- canonical and JSON-LD problems

It does not tell you whether Google has indexed the page.

## Use it

No install, account or key. Server address (Streamable HTTP):

```
https://indexsentinelapp.com/mcp
```

Claude Code:

```bash
claude mcp add --transport http indexsentinel https://indexsentinelapp.com/mcp
```

Limits: 10 checks an hour per IP, plus a shared hourly limit. A check can take up to 90 seconds.

More: https://indexsentinelapp.com/noindex-checker

## About this folder

`server.py` is the code that runs at that address. It is a thin layer: the page check itself runs on IndexSentinel's servers, so this file alone does not check pages on your machine.
