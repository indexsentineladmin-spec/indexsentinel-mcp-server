# IndexSentinel MCP Server & n8n B2B Workflows (EU VIES VAT, App Stores & SEO)

Zero-dependency **Model Context Protocol (MCP)** stdio server (Python 3.10+ standard library only) and ready-to-import **n8n** workflows for European B2B company enrichment, live **European Commission VIES VAT verification**, App Store intelligence, and Manifest V3 extension auditing.

- **Live API Playground (Zero Signup):** [https://indexsentinelapp.com/apis#playground](https://indexsentinelapp.com/apis#playground)
- **Claim Free 7-Day API Key (`50 calls/day`):** [https://indexsentinelapp.com/apis#get-key](https://indexsentinelapp.com/apis#get-key)
- **Bulk Pay-Per-Event Apify Store Actors (`@indexsentinel`):** [https://apify.com/indexsentinel](https://apify.com/indexsentinel)
- **OpenAPI 3.0 Spec:** [https://indexsentinelapp.com/api/v1/data/openapi.json](https://indexsentinelapp.com/api/v1/data/openapi.json)

---

## Included MCP Tools (`indexsentinel_mcp.py`)

| Tool | Description |
|---|---|
| `enrich_eu_company_vies` | Extract European Impressum/Note Legali/Mentions Légales, EU VAT/P.IVA, Italian PEC, HRB/REA IDs, managing directors, Tech Stack (`Shopify`, `WooCommerce`, `Webflow`, `Next.js`, `Cloudflare`, `Klaviyo`, `Stripe`, `HubSpot`), and **live European Commission VIES VAT validation** (`isValid`, official `legalName`, `registeredAddress`). |
| `search_apple_app_store` | Search iOS App Store apps, ratings, versions, bundle IDs & developer URLs across 150+ country storefronts. |
| `inspect_chrome_extension` | Extract Chrome Web Store user counts, ratings, publisher contact emails/websites & parsed Manifest V2/V3 permissions. |
| `inspect_shopify_app` | Extract Shopify App Store pricing plans, ratings, Built for Shopify badges & developer metadata. |
| `fetch_substack_posts` | Fetch recent or top Substack newsletter posts via JSON archive + zero-proxy RSS fallback. |

---

## Quick Start (Claude Desktop / Cursor / Windsurf — Zero `pip install`)

1. Download [`indexsentinel_mcp.py`](https://indexsentinelapp.com/static/integrations/indexsentinel_mcp.py) (uses 100% Python stdlib `json` + `urllib.request`).
2. Grab a free 7-day `INDEXSENTINEL_API_KEY` at [https://indexsentinelapp.com/apis#get-key](https://indexsentinelapp.com/apis#get-key).
3. Add to your `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "indexsentinel-data": {
      "command": "python",
      "args": ["/absolute/path/to/indexsentinel_mcp.py"],
      "env": {
        "INDEXSENTINEL_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

---

## Included n8n Workflow Templates

- **`n8n-eu-vies-lead-enrichment.json`** — Enriches EU domains via `/api/v1/data/eu-impressum?verify_vies=true` and filters verified active VIES VAT companies for CRM/Clay/outbound sync.
- **`n8n-shopify-churn-intel.json`** — Scheduled Shopify App Store competitor pricing & rating tracker.

---

## Need Bulk Runs (`5,000+` Domains / Apps)?

Run our pure-HTTP Pay-Per-Event Actors directly on Apify Store:
- [EU Company Enrichment: Impressum, VIES VAT, PEC & Tech Stack](https://apify.com/indexsentinel/eu-impressum-vat-contact-extractor) (`$2.50 / 1,000 domains`)
- [Shopify App Store & Reviews Scraper](https://apify.com/indexsentinel/shopify-app-store-scraper)
- [Apple App Store & Reviews Scraper](https://apify.com/indexsentinel/apple-app-store-scraper)
- [Chrome Web Store Extensions & Developer Leads Scraper](https://apify.com/indexsentinel/chrome-web-store-scraper)
- [Substack Publications & Archive Posts Scraper](https://apify.com/indexsentinel/substack-publications-posts-scraper)
- [SSR vs. Headless Chromium SEO Regression Checker](https://apify.com/indexsentinel/ssr-js-seo-regression-checker)
