import click

from twitter_tools import api, cache
from twitter_tools.config import Config, load_config
from twitter_tools.likes_manager import LikesManager

POSTS_PER_REQUEST = 100


def get_config() -> Config:
    try:
        return load_config()
    except ValueError as e:
        raise click.ClickException(str(e)) from e


@click.group()
def main() -> None:
    """Manage your Twitter/X liked posts."""
    pass


@main.command()
@click.option("--confirm", is_flag=True, help="Confirm the sync operation")
@click.option("--max", "max_posts", type=int, help="Maximum posts to fetch")
@click.option("--all", "fetch_all", is_flag=True, help="Fetch all likes (no limit)")
def sync(confirm: bool, max_posts: int | None, fetch_all: bool) -> None:
    """Fetch and cache liked posts from the API."""
    config = get_config()

    if fetch_all:
        limit = None
        if not confirm:
            click.echo("Warning: Fetching ALL likes may use many API requests.")
            click.echo("Use --all --confirm to proceed.")
            return
    else:
        limit = max_posts or config.max_posts
        estimated_requests = (limit + POSTS_PER_REQUEST - 1) // POSTS_PER_REQUEST
        msg = f"This will fetch up to {limit} posts (~{estimated_requests} requests)."
        click.echo(msg)
        if not confirm:
            click.echo("Use --confirm to proceed, or --max N to change limit.")
            return

    client = api.create_client(config)
    manager = LikesManager(client, config.user_id)

    def on_progress(count: int) -> None:
        click.echo(f"\rFetching likes... {count} posts", nl=False)

    posts = manager.sync_likes(max_posts=limit, on_progress=on_progress)
    click.echo(f"\nDone. Cached {len(posts)} posts.")


@main.command("list")
def list_likes() -> None:
    """Show cached liked posts."""
    config = get_config()
    posts, cached_at = cache.load_likes(config.user_id)

    if not posts:
        click.echo("No cached likes. Run 'twitter-likes sync --confirm' first.")
        return

    if cached_at:
        click.echo(f"Cached at: {cached_at.strftime('%Y-%m-%d %H:%M:%S')}")
    click.echo(f"Total: {len(posts)} posts\n")

    for post in posts[:20]:
        username = post.author_username or post.author_id
        text = post.text[:60].replace("\n", " ")
        if len(post.text) > 60:
            text += "..."
        status = ""
        if post.is_accessible is False:
            status = " [INACCESSIBLE]"
        elif post.is_accessible is True:
            status = " [OK]"
        click.echo(f"  {post.id} @{username}: {text}{status}")

    if len(posts) > 20:
        click.echo(f"\n  ... and {len(posts) - 20} more")


@main.command()
def check() -> None:
    """Check for inaccessible posts (deleted/suspended)."""
    config = get_config()
    posts, _ = cache.load_likes(config.user_id)

    if not posts:
        click.echo("No cached likes. Run 'twitter-likes sync --confirm' first.")
        return

    client = api.create_client(config)
    manager = LikesManager(client, config.user_id)

    def on_progress(current: int, total: int) -> None:
        click.echo(f"\rChecking posts... {current}/{total}", nl=False)

    inaccessible = manager.check_accessibility(on_progress=on_progress)
    click.echo()

    if not inaccessible:
        click.echo("All posts are accessible.")
        return

    click.echo(f"\nFound {len(inaccessible)} inaccessible posts:\n")
    for post in inaccessible:
        username = post.author_username or post.author_id
        text = post.text[:50].replace("\n", " ")
        if len(post.text) > 50:
            text += "..."
        click.echo(f"  {post.id} @{username}: {text}")

    click.echo(
        "\nUse 'twitter-likes unlike --inaccessible' to remove likes from these posts."
    )


@main.command()
@click.argument("post_ids", nargs=-1)
@click.option(
    "--inaccessible", is_flag=True, help="Unlike all inaccessible posts from cache"
)
@click.option("--confirm", is_flag=True, help="Confirm bulk unlike operations")
def unlike(post_ids: tuple[str, ...], inaccessible: bool, confirm: bool) -> None:
    """Unlike specific posts or all inaccessible posts."""
    config = get_config()
    client = api.create_client(config)
    manager = LikesManager(client, config.user_id)

    if inaccessible:
        posts_to_unlike = manager.get_inaccessible()
        if not posts_to_unlike:
            click.echo("No inaccessible posts in cache.")
            click.echo("Run 'twitter-likes check' first to identify them.")
            return

        ids = [p.id for p in posts_to_unlike]
        click.echo(f"Found {len(ids)} inaccessible posts to unlike.")

        if len(ids) > 10 and not confirm:
            click.echo("Use --confirm to unlike more than 10 posts at once.")
            return
    elif post_ids:
        ids = list(post_ids)
    else:
        click.echo("Provide post IDs or use --inaccessible flag.")
        return

    click.echo(f"Unliking {len(ids)} posts...")
    unliked = manager.unlike(ids)
    click.echo(f"Successfully unliked {len(unliked)} posts.")

    failed = set(ids) - set(unliked)
    if failed:
        click.echo(f"Failed to unlike: {', '.join(failed)}")


if __name__ == "__main__":
    main()
