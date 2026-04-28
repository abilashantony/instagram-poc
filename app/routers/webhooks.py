# app/routers/webhooks.py
from fastapi import APIRouter
from app.services.supabase import supabase_client

router = APIRouter(prefix="/api/events", tags=["Events"])

@router.get("/")
async def get_events(limit: int = 50):
    result = supabase_client \
        .table("webhooks") \
        .select("*") \
        .order("created_at", desc=True) \
        .limit(limit) \
        .execute()
    return result.data