from collections.abc import Callable

from xdk import Client

from twitter_tools import accessibility, api, cache
from twitter_tools.models import Post


class LikesManager:
    def __init__(self, client: Client, user_id: str) -> None:
        self.client = client
        self.user_id = user_id

    def sync_likes(
        self,
        max_posts: int | None = None,
        on_progress: Callable[[int], None] | None = None,
    ) -> list[Post]:
        """Fetch likes from API and update cache."""
        posts = []
        for post in api.get_liked_posts(self.client, self.user_id, max_posts):
            posts.append(post)
            if on_progress:
                on_progress(len(posts))

        cache.save_likes(self.user_id, posts)
        return posts

    def list_likes(self) -> list[Post]:
        """Return cached likes."""
        posts, _ = cache.load_likes(self.user_id)
        return posts

    def check_accessibility(
        self,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> list[Post]:
        """Check each cached post and return inaccessible ones.

        Updates cache with accessibility status.
        """
        posts, _ = cache.load_likes(self.user_id)
        inaccessible = []

        for i, post in enumerate(posts):
            post.is_accessible = accessibility.check_post(post.id)
            if not post.is_accessible:
                inaccessible.append(post)
            if on_progress:
                on_progress(i + 1, len(posts))

        cache.save_likes(self.user_id, posts)
        return inaccessible

    def unlike(self, post_ids: list[str]) -> list[str]:
        """Unlike specified posts. Returns list of successfully unliked IDs."""
        unliked = []
        for post_id in post_ids:
            if api.unlike_post(self.client, self.user_id, post_id):
                unliked.append(post_id)

        # Remove unliked posts from cache
        posts, _ = cache.load_likes(self.user_id)
        posts = [p for p in posts if p.id not in unliked]
        cache.save_likes(self.user_id, posts)

        return unliked

    def get_inaccessible(self) -> list[Post]:
        """Return cached posts marked as inaccessible."""
        posts, _ = cache.load_likes(self.user_id)
        return [p for p in posts if p.is_accessible is False]
