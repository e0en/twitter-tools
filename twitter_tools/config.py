import os
from dataclasses import dataclass


@dataclass
class Config:
    api_key: str
    api_secret: str
    access_token: str
    access_token_secret: str
    user_id: str
    max_posts: int = 500


def load_config() -> Config:
    api_key = os.environ.get("TWITTER_API_KEY")
    api_secret = os.environ.get("TWITTER_API_SECRET")
    access_token = os.environ.get("TWITTER_ACCESS_TOKEN")
    access_token_secret = os.environ.get("TWITTER_ACCESS_TOKEN_SECRET")
    user_id = os.environ.get("TWITTER_USER_ID")
    max_posts_str = os.environ.get("TWITTER_MAX_POSTS", "500")

    missing = []
    if not api_key:
        missing.append("TWITTER_API_KEY")
    if not api_secret:
        missing.append("TWITTER_API_SECRET")
    if not access_token:
        missing.append("TWITTER_ACCESS_TOKEN")
    if not access_token_secret:
        missing.append("TWITTER_ACCESS_TOKEN_SECRET")
    if not user_id:
        missing.append("TWITTER_USER_ID")

    if missing:
        msg = f"Missing required environment variables: {', '.join(missing)}"
        raise ValueError(msg)

    # Type narrowing: after validation, all values are non-None
    assert api_key is not None
    assert api_secret is not None
    assert access_token is not None
    assert access_token_secret is not None
    assert user_id is not None

    return Config(
        api_key=api_key,
        api_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
        user_id=user_id,
        max_posts=int(max_posts_str),
    )
