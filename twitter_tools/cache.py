import json
from datetime import datetime
from pathlib import Path

from twitter_tools.models import Post

CACHE_DIR = Path.home() / ".twitter_tools" / "cache"


def _get_cache_path(user_id: str) -> Path:
    return CACHE_DIR / f"{user_id}.json"


def _post_to_dict(post: Post) -> dict:
    return {
        "id": post.id,
        "text": post.text,
        "author_id": post.author_id,
        "author_username": post.author_username,
        "created_at": post.created_at.isoformat() if post.created_at else None,
        "is_accessible": post.is_accessible,
    }


def _dict_to_post(data: dict) -> Post:
    created_at = None
    if data.get("created_at"):
        created_at = datetime.fromisoformat(data["created_at"])

    return Post(
        id=data["id"],
        text=data["text"],
        author_id=data["author_id"],
        author_username=data.get("author_username"),
        created_at=created_at,
        is_accessible=data.get("is_accessible"),
    )


def load_likes(user_id: str) -> tuple[list[Post], datetime | None]:
    cache_path = _get_cache_path(user_id)
    if not cache_path.exists():
        return [], None

    with open(cache_path) as f:
        data = json.load(f)

    posts = [_dict_to_post(p) for p in data.get("posts", [])]
    cached_at = None
    if data.get("cached_at"):
        cached_at = datetime.fromisoformat(data["cached_at"])

    return posts, cached_at


def save_likes(user_id: str, posts: list[Post]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = _get_cache_path(user_id)

    data = {
        "cached_at": datetime.now().isoformat(),
        "posts": [_post_to_dict(p) for p in posts],
    }

    with open(cache_path, "w") as f:
        json.dump(data, f, indent=2)
