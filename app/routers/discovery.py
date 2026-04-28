from fastapi import APIRouter
from app.services.instagram import search_hashtag, get_business_account

router = APIRouter(prefix="/api/discover", tags=["Discovery"])


@router.get("/hashtag/{tag}")
async def hashtag(tag: str):
    """
    Search recent posts for a hashtag.
    WARNING: Meta enforces a 30 unique hashtags/week limit.
    Only call this when the user explicitly requests it.
    """
    return await search_hashtag(tag)


@router.get("/account/{username}")
async def account(username: str):
    """Fetch profile and recent posts of any public Business/Creator account."""
    return await get_business_account(username)