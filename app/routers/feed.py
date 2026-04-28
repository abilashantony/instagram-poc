from fastapi import APIRouter
from app.services.instagram import get_feed, get_media_info

router = APIRouter(prefix="/api/feed", tags=["Feed"])


@router.get("/")
async def feed():
    """Returns own account's recent posts."""
    return await get_feed()


@router.get("/{media_id}")
async def media_info(media_id: str):
    """Returns details of a single post."""
    return await get_media_info(media_id)