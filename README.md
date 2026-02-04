# Twitter Likes Manager

CLI tool to manage liked posts on X (Twitter).

## Features

- Fetch and cache liked posts locally
- Check for inaccessible posts (deleted/suspended)
- Unlike posts individually or in bulk
- Cost safety controls to prevent runaway API spending

## Requirements

- Python 3.14+
- Twitter API v2 Basic tier access

## Installation

```bash
uv sync
```

## Configuration

Set these environment variables:

```bash
export TWITTER_API_KEY="your-api-key"
export TWITTER_API_SECRET="your-api-secret"
export TWITTER_ACCESS_TOKEN="your-access-token"
export TWITTER_ACCESS_TOKEN_SECRET="your-access-token-secret"
export TWITTER_USER_ID="your-numeric-user-id"
export TWITTER_MAX_POSTS="500"  # optional, default: 500
```

Note: `TWITTER_USER_ID` must be a numeric ID, not a username.

## Usage

```bash
# Show help
twitter-likes --help

# Fetch and cache likes (requires --confirm)
twitter-likes sync --confirm
twitter-likes sync --max 200 --confirm
twitter-likes sync --all --confirm

# List cached likes
twitter-likes list

# Check for inaccessible posts
twitter-likes check

# Unlike specific posts
twitter-likes unlike 1234567890 9876543210

# Unlike all inaccessible posts
twitter-likes unlike --inaccessible --confirm
```

## Cache Location

Cached data is stored at `~/.twitter_tools/cache/{user_id}.json`.
