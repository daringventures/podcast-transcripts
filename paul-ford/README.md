# Paul Ford — Collected Writing

## Sources
- NYT Opinion (subscriber, cookies in Doppler)
- Wired (subscriber, cookies needed)
- Bloomberg Businessweek (subscriber, cookies needed)
- ftrain.com (public, no auth)
- Medium (public)

## Auth Notes
- NYT cookies exported 2026-03-20, stored at C:/dev/nyt_cookies.json
- Chrome v130+ requires admin for cookie decryption (app-bound encryption)
- Playwright MCP can render NYT articles without login (for now)
- For future paywalled scraping: use Playwright to log in, save session, then scrape
- Bloomberg blocks Firecrawl entirely — Playwright is the only option
