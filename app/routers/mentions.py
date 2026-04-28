from fastapi import APIRouter
from app.services.instagram import get_mentions
from app.config import settings

router = APIRouter(prefix="/api/mentions", tags=["Mentions"])

# Hardcode your Instagram username here — used for @mention scanning
YOUR_USERNAME = "abhilash.techv"


@router.get("/")
async def mentions():
    """
    Returns:
    - tagged_posts: posts where your account is photo/video tagged
    - comment_mentions: comments on your own posts that contain @your_username
    """
    return await get_mentions(YOUR_USERNAME)