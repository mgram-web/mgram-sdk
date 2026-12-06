# MGRAM MCP server

Run Telegram ads from an AI assistant. [MGRAM](https://mgram.biz/en?utm_source=github&utm_medium=mgram-sdk&utm_campaign=en&utm_content=top) is an ad network inside Telegram: it delivers your post to the people who use Telegram bots, groups and channels. The hosted MCP server lets Claude, ChatGPT, Cursor, VS Code, Gemini CLI and other MCP clients quote, launch and track these campaigns for you.

[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/github-com-mgram-web-mgram-sdk-tree-main-mcp)
[![MGRAM MCP connector](https://glama.ai/mcp/connectors/io.github.mgram-web/mgram/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.mgram-web/mgram)

<a href="https://cursor.com/en/install-mcp?name=mgram&config=eyJ1cmwiOiAiaHR0cHM6Ly9tY3AubWdyYW0uYml6L21jcCJ9">Add to Cursor</a> &nbsp;·&nbsp; <a href="https://vscode.dev/redirect/mcp/install?name=mgram&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A//mcp.mgram.biz/mcp%22%7D">Install in VS Code</a>

| | |
|---|---|
| Endpoint | `https://mcp.mgram.biz/mcp` |
| Transport | Streamable HTTP |
| Sign-in | OAuth 2.1 (dynamic client registration), or a personal key as a Bearer token |
| Registry name | `io.github.mgram-web/mgram` |
| Money | Nothing is spent without your explicit yes; withdrawals are not available through MCP |

## What the assistant can do

| Area | Tools |
|---|---|
| Account | `get_account`, `get_overview`, `get_updates`, `get_finance` |
| Bot broadcasts | `get_order_options`, `estimate_mailing`, `compare_mailing_variants`, `quote_mailing`, `create_mailing` |
| Reply Ads (an ad right after the bot's answer) | `quote_impressions`, `create_impressions` |
| Channel and group subscribers | `check_channel`, `quote_subscribers`, `create_subscribers` |
| Bot and Mini App starts | `list_targets`, `quote_bot_starts` |
| Orders | `list_orders`, `get_order`, `get_order_details`, `manage_order`, `cancel_order`, `update_order_targeting`, `get_orders_performance` |
| Posts | `save_post`, `set_post_media`, `copy_post`, `submit_post`, `list_posts`, `get_post_examples`, `get_emoji_pack` |
| Budgets for a goal | `get_budget_options`, `create_budget`, `update_budget` |
| Tracking links | `create_utm_project`, `create_utm_link`, `get_utm_stats`, `get_utm_feed` |
| Top-ups | `list_topup_methods`, `create_topup_invoice`, `get_topup_status` |
| Your own bots | `list_bots`, `get_bot`, `get_bot_stats`, `set_bot_setting`, `list_chats` |
| Market data | `get_market_trends` |

Spending tools take a one-time quote from the matching `quote_*` tool plus `confirm=true`, so the assistant has to show you the price first. Each connection can have a daily spending limit and switched-off services.

## Connect

**Claude** (claude.ai and Claude Desktop): Settings → Connectors → Add custom connector → name `MGRAM`, URL `https://mcp.mgram.biz/mcp` → Connect, then sign in to MGRAM.

**Claude Code**

```bash
claude mcp add --transport http mgram https://mcp.mgram.biz/mcp
```

Then run `/mcp`, choose `mgram` and authenticate.

**ChatGPT**: Settings → Apps & Connectors → Advanced → developer mode → Create: name `MGRAM`, URL `https://mcp.mgram.biz/mcp`, authentication OAuth.

**Cursor** (`~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "mgram": { "url": "https://mcp.mgram.biz/mcp" }
  }
}
```

**VS Code** (`.vscode/mcp.json`)

```json
{
  "servers": {
    "mgram": { "type": "http", "url": "https://mcp.mgram.biz/mcp" }
  }
}
```

**Gemini CLI** (`~/.gemini/settings.json`)

```json
{
  "mcpServers": {
    "mgram": { "httpUrl": "https://mcp.mgram.biz/mcp" }
  }
}
```

Clients that cannot sign in through OAuth can use a personal key: create it in the [MGRAM panel](https://app.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=en&utm_content=mcp) under Settings → AI assistants and send it as `Authorization: Bearer mgram_sk_...`.

## Example requests

- "How much would it cost to reach 10,000 users of crypto bots in Uzbekistan? Show me the quote."
- "Make a post for my channel, show me the preview, then quote 500 subscribers and wait for my yes."
- "Which of my last three campaigns brought the cheapest clicks? Move the rest of the budget there."

## Links

[Step-by-step guide](https://mgram.biz/en/blog/telegram-ads-with-chatgpt-and-claude?utm_source=github&utm_medium=mgram-sdk&utm_campaign=en&utm_content=mcp) &nbsp;·&nbsp; [mgram.biz](https://mgram.biz/en?utm_source=github&utm_medium=mgram-sdk&utm_campaign=en&utm_content=mcp) &nbsp;·&nbsp; [API docs](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=en&utm_content=mcp) &nbsp;·&nbsp; [Telegram bot @mgram](https://t.me/mgram?start=gh_s_en_mcp) &nbsp;·&nbsp; [support@mgram.biz](mailto:support@mgram.biz)

For bot owners who want to earn from ads instead: [Python SDK](https://github.com/mgram-web/mgram-sdk) (`pip install mgram-sdk`), [JavaScript SDK](https://www.npmjs.com/package/mgram-sdk) (`npm i mgram-sdk`) and the [bot template](https://github.com/mgram-web/telegram-bot-monetization).
