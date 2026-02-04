# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Architecture

CLI for managing Twitter/X likes. Requires Twitter API v2 Basic tier.

- `cli.py` - Click commands (sync, list, check, unlike)
- `likes_manager.py` - Business logic coordinating API and cache
- `api.py` - Twitter API via xdk with OAuth1
- `cache.py` - JSON persistence at `~/.twitter_tools/cache/{user_id}.json`
- `accessibility.py` - HTTP HEAD to check post accessibility
- `config.py` - Env var loading
- `models.py` - Post dataclass

Data flow: `sync` fetches via API → cache; `check` tests accessibility → updates cache; `unlike` removes via API → updates cache.

Config via env vars: `TWITTER_API_KEY`, `TWITTER_API_SECRET`, `TWITTER_ACCESS_TOKEN`, `TWITTER_ACCESS_TOKEN_SECRET`, `TWITTER_USER_ID`.
