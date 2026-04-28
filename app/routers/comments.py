from fastapi import APIRouter
from pydantic import BaseModel
from app.services.instagram import get_comments, post_comment, reply_to_comment
from app.services.gemini import generate_reply, classify_comment

router = APIRouter(prefix="/api/comments", tags=["Comments"])


class MessageBody(BaseModel):
    message: str


class ReplyRequest(BaseModel):
    comment_text: str
    post_caption: str = ""


@router.get("/{media_id}")
async def comments(media_id: str):
    """Fetch all comments on a post."""
    return await get_comments(media_id)


@router.post("/{media_id}")
async def add_comment(media_id: str, body: MessageBody):
    """Post a comment on a media object."""
    return await post_comment(media_id, body.message)


@router.post("/{comment_id}/reply")
async def reply(comment_id: str, body: MessageBody):
    """Reply to a specific comment by comment ID."""
    return await reply_to_comment(comment_id, body.message)


@router.post("/generate-reply")
async def ai_generate_reply(body: ReplyRequest):
    """
    Use Gemini to generate a suggested reply for a given comment.
    Also classifies the comment type.
    Returns: { reply, category }
    """
    reply_text = await generate_reply(body.comment_text, body.post_caption)
    category = await classify_comment(body.comment_text)
    return {"reply": reply_text, "category": category}