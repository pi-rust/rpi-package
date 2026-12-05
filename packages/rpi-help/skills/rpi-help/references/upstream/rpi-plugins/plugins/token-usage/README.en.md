# Token Usage

[中文](README.md) · English

![The WorkrPi Token Usage dashboard shows daily trends, token breakdown, cache activity, and costs](screenshots/token-overview-en.png)

![An expanded session shows tokens, cache activity, request count, and cost](screenshots/token-session-en.png)

![The dashboard filters usage to demo / Cedar over the last 30 days](screenshots/token-filter-en.png)

## Installation

Use WorkrPi 0.1.39 or a newer compatible version. Open **Settings → Integrations → Resource Catalog → Plugins** and import `token-usage-1.0.2.tar`. Confirm read access to the node list and usage history, then open **Token Usage** from the home sidebar.

You can also install it with the matching CLI.

```sh
rpi-work install token-usage-1.0.2.tar \
  --grant-panel desktop.usageNodes --grant-panel desktop.queryUsage
```

- Choose the last 7, 30, or 90 days using local dates. Filter by connected node, provider, or model. Expand a session to see its token usage, cache activity, requests, and cost.
- Totals come from the original node records. Missing fields appear as `—`. The panel shows gaps in historical coverage reported by nodes.
- Load trends on demand. The 90-day view groups results into three-day intervals. The current host queries one interval at a time, so loading several intervals can take a while. The chart marks intervals left uncovered after a query failure or scan limit.
- The current API provides session IDs. Sessions are sorted by usage. Light and dark themes follow the WorkrPi appearance setting.
