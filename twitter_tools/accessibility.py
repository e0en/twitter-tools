import requests

TIMEOUT = 10


def check_post(post_id: str) -> bool:
    """Check if a post is accessible via web.

    Returns True if accessible, False if deleted/suspended/private.
    """
    url = f"https://x.com/i/status/{post_id}"
    try:
        response = requests.head(url, timeout=TIMEOUT, allow_redirects=True)
        return response.status_code == 200
    except requests.RequestException:
        return False
