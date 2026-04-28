import httpx
from app.config import settings

BASE = "https://graph.facebook.com/v19.0"


async def get_feed():
    """Fetch own account's media feed."""
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{BASE}/{settings.ig_user_id}/media",
            params={
                "fields": "id,caption,media_type,media_url,thumbnail_url,comments_count,like_count,timestamp,permalink",
                "access_token": settings.access_token,
            },
        )
    data = r.json()
    return data.get("data", [])


async def get_media_info(media_id: str):
    """Fetch single post details."""
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{BASE}/{media_id}",
            params={
                "fields": "id,caption,media_type,media_url,thumbnail_url,comments_count,like_count,timestamp,permalink",
                "access_token": settings.access_token,
            },
        )
    return r.json()


async def get_comments(media_id: str):
    """Read all comments on a post."""
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{BASE}/{media_id}/comments",
            params={
                "fields": "id,text,username,timestamp",
                "access_token": settings.access_token,
            },
        )
    data = r.json()
    return data.get("data", [])


async def post_comment(media_id: str, message: str):
    """Post a comment on a media object."""
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{BASE}/{media_id}/comments",
            params={
                "message": message,
                "access_token": settings.access_token,
            },
        )
    return r.json()


async def reply_to_comment(comment_id: str, message: str):
    """Reply to a specific comment."""
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{BASE}/{comment_id}/replies",
            params={
                "message": message,
                "access_token": settings.access_token,
            },
        )
    return r.json()


async def search_hashtag(hashtag: str):
    """
    Search recent media for a hashtag.
    NOTE: Limited to 30 unique hashtags per week per IG user.
    Call this only when the user explicitly triggers it.
    """
    async with httpx.AsyncClient() as client:
        # Step 1: get hashtag ID
        r = await client.get(
            f"{BASE}/ig_hashtag_search",
            params={
                "user_id": settings.ig_user_id,
                "q": hashtag,
                "access_token": settings.access_token,
            },
        )
        result = r.json()
        if "error" in result:
            return {"error": result["error"]["message"]}

        hashtag_id = result["data"][0]["id"]

        # Step 2: get recent media for that hashtag
        r2 = await client.get(
            f"{BASE}/{hashtag_id}/recent_media",
            params={
                "user_id": settings.ig_user_id,
                "fields": "id,caption,media_type,permalink,timestamp",
                "access_token": settings.access_token,
            },
        )
        posts = r2.json()

    if "error" in posts:
        return {"error": posts["error"]["message"]}

    return posts.get("data", [])


async def get_business_account(username: str):
    """Fetch posts from any public Instagram Business/Creator account."""
    fields = (
        f"business_discovery.username({username})"
        f"{{id,username,followers_count,media_count,"
        f"media{{id,caption,media_type,permalink,timestamp}}}}"
    )
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{BASE}/{settings.ig_user_id}",
            params={
                "fields": fields,
                "access_token": settings.access_token,
            },
        )
    result = r.json()
    if "error" in result:
        return {"error": result["error"]["message"]}
    return result.get("business_discovery", {})


async def get_mentions(your_username: str):
    """
    Scan comments on own posts for @mentions of your account.
    Also fetches posts where your account is photo/video tagged.
    """
    async with httpx.AsyncClient() as client:
        # Tagged posts
        r_tags = await client.get(
            f"{BASE}/{settings.ig_user_id}/tags",
            params={
                "fields": "id,caption,media_type,permalink,timestamp,username",
                "access_token": settings.access_token,
            },
        )

        # Own posts with comments
        r_media = await client.get(
            f"{BASE}/{settings.ig_user_id}/media",
            params={
                "fields": "id,permalink,comments{id,text,username,timestamp}",
                "access_token": settings.access_token,
            },
        )

    tagged = r_tags.json().get("data", [])
    media = r_media.json().get("data", [])

    comment_mentions = []
    for post in media:
        for comment in post.get("comments", {}).get("data", []):
            if f"@{your_username}" in comment.get("text", ""):
                comment_mentions.append({
                    "post_permalink": post.get("permalink"),
                    "comment_id": comment.get("id"),
                    "username": comment.get("username"),
                    "text": comment.get("text"),
                    "timestamp": comment.get("timestamp"),
                })

    return {
        "tagged_posts": tagged,
        "comment_mentions": comment_mentions,
    }