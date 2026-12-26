"""IndexSentinel: public MCP server. One read-only tool on top of the free page check.

Runs as its own small process behind the site's reverse proxy (path /mcp).
Env: IS_SCAN_URL (existing scan endpoint), IS_PORT, IS_PER_IP_HOUR, IS_TOTAL_HOUR.
The caller's IP goes to the scan endpoint as X-Forwarded-For (the site trusts it only from localhost),
so the site's own hourly limit per IP keeps working and needs no exception.
"""

import asyncio
import ipaddress
import os
import time
from collections import defaultdict, deque
from typing import Annotated
from urllib.parse import urlsplit

import httpx
import uvicorn
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field

SCAN_URL = os.environ.get("IS_SCAN_URL", "http://127.0.0.1:8090/api/public/scan")
PORT = int(os.environ.get("IS_PORT", "8765"))
PER_IP = int(os.environ.get("IS_PER_IP_HOUR", "10"))
TOTAL = int(os.environ.get("IS_TOTAL_HOUR", "60"))
SITE = "https://indexsentinelapp.com"
HOSTS = ["indexsentinelapp.com", "127.0.0.1:*", "localhost:*"]

mcp = MCPServer(
    "indexsentinel",
    title="IndexSentinel noindex check",
    version="1.0.0",
    website_url=f"{SITE}/noindex-checker",
    instructions=(
        "Use check_page_indexability when someone asks why a page is missing from Google, or wants to "
        "check a live page after a deploy. It reads the raw HTML, the response headers and the page after "
        "JavaScript. It cannot tell whether Google has indexed the page."
    ),
)

_hits: dict[str, deque] = defaultdict(deque)
_slots = asyncio.Semaphore(2)  # the check opens a browser: keep the server light


def _allowed(ip: str, now: float | None = None) -> bool:
    now = time.monotonic() if now is None else now
    for key in list(_hits):
        while _hits[key] and now - _hits[key][0] > 3600:
            _hits[key].popleft()
        if not _hits[key]:
            del _hits[key]
    if len(_hits.get(ip, ())) >= PER_IP or sum(map(len, _hits.values())) >= TOTAL:
        return False
    _hits[ip].append(now)
    return True


def _client_ip(ctx: Context) -> str:
    # X-Real-IP must be set by our reverse proxy, never trusted from the client.
    try:
        return str(ipaddress.ip_address((ctx.headers or {}).get("x-real-ip", "")))
    except ValueError:
        return "unknown"


def _report(url: str, data: dict) -> str:
    incidents = data.get("incidents") or []
    status = str(data.get("status", "unknown"))
    lines = [f"Page: {url}", f"Check status: {status}"]
    if incidents:
        lines.append("Problems found:")
        lines += [f"- {i.get('severity')}: {i.get('code')}. {i.get('message')}" for i in incidents]
    elif status == "clean":
        lines.append("No problems found. This does not mean Google has indexed the page.")
    else:
        lines.append("No problem was reported, but the check did not finish as clean. Do not treat it as a pass.")
    lines.append(f"Details and free monitoring: {SITE}/noindex-checker?utm_source=mcp&utm_medium=assistant")
    return "\n".join(lines)


@mcp.tool(
    title="Check if a page can be indexed",
    annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True),
)
async def check_page_indexability(
    url: Annotated[str, Field(description="Full public URL, starting with http:// or https://", max_length=2048)],
    ctx: Context,
) -> str:
    """Check one live page for problems that can keep it out of Google: noindex in the HTML,
    in the X-Robots-Tag header or added by JavaScript, plus canonical and JSON-LD problems.
    Read-only, free, no account. Takes up to 90 seconds. Does not say whether Google has indexed the page."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username:
        raise ToolError("Send a full public URL, for example https://example.com/pricing")
    ip = _client_ip(ctx)
    if not _allowed(ip):
        raise ToolError(f"Hourly limit reached. Try again later or use {SITE}/noindex-checker")
    headers = {"User-Agent": "indexsentinel-mcp/1.0"}
    if ip != "unknown":
        headers["X-Forwarded-For"] = ip
    try:
        async with _slots, httpx.AsyncClient(timeout=90) as client:
            resp = await client.post(
                f"{SCAN_URL}?utm_source=mcp&utm_medium=assistant", json={"url": url.strip()}, headers=headers
            )
    except httpx.HTTPError as exc:
        raise ToolError("The check did not finish. No result for this page.") from exc
    if resp.status_code == 400:
        raise ToolError("This address cannot be checked: it must be a public web page.")
    if resp.status_code != 200:
        raise ToolError(f"The check could not run (code {resp.status_code}). No result for this page.")
    return _report(url.strip(), resp.json())


app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    json_response=True,
    stateless_http=True,
    max_request_body_size=65536,
    transport_security=TransportSecuritySettings(allowed_hosts=HOSTS, allowed_origins=[SITE, "https://claude.ai", "https://chatgpt.com"]),
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, access_log=False)
