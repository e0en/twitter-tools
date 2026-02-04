from collections.abc import Iterator
from datetime import datetime

from xdk import Client
from xdk.oauth1_auth import OAuth1

from twitter_tools.config import Config
from twitter_tools.models import Post


def create_client(config: Config) -> Client:
    auth = OAuth1(
        api_key=config.api_key,
        api_secret=config.api_secret,
        callback="oob",
        access_token=config.access_token,
        access_token_secret=config.access_token_secret,
    )
    return Client(auth=auth)


def get_liked_posts(
    client: Client,
    user_id: str,
    max_posts: int | None = None,
) -> Iterator[Post]:
    """Yield liked posts, respecting max_posts limit."""
    count = 0
    for page in client.users.get_liked_posts(
        id=user_id,
        max_results=100,
        tweet_fields=["created_at", "author_id", "text"],
        expansions=["author_id"],
        user_fields=["username"],
    ):
        data = getattr(page, "data", None) or []
        includes = getattr(page, "includes", {}) or {}
        users = {u["id"]: u for u in includes.get("users", [])}

        for tweet in data:
            author_id = tweet.get("author_id", "")
            author = users.get(author_id, {})

            created_at = None
            if tweet.get("created_at"):
                created_at = datetime.fromisoformat(
                    tweet["created_at"].replace("Z", "+00:00")
                )

            yield Post(
                id=tweet["id"],
                text=tweet.get("text", ""),
                author_id=author_id,
                author_username=author.get("username"),
                created_at=created_at,
            )

            count += 1
            if max_posts and count >= max_posts:
                return


def unlike_post(client: Client, user_id: str, post_id: str) -> bool:
    """Unlike a post. Returns True if successful."""
    response = client.users.unlike_post(id=user_id, tweet_id=post_id)
    data = getattr(response, "data", {}) or {}
    return data.get("liked") is False
