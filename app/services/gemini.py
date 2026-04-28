import google.generativeai as genai
from app.config import settings

genai.configure(api_key=settings.gemini_api_key)
model = genai.GenerativeModel("gemini-1.5-flash")


async def generate_reply(comment_text: str, post_caption: str = "") -> str:
    """
    Generate a friendly, on-brand reply to an Instagram comment.
    Uses the post caption as context if available.
    """
    context = f'The post caption is: "{post_caption}"\n\n' if post_caption else ""

    prompt = (
        f"{context}"
        f'A user left this comment on an Instagram post: "{comment_text}"\n\n'
        "Write a short, friendly, genuine Instagram reply to this comment. "
        "Keep it under 2 sentences. Do not use hashtags. Do not use emojis unless the comment itself uses them. "
        "Sound human, not like a bot. Only return the reply text, nothing else."
    )

    response = model.generate_content(prompt)
    return response.text.strip()


async def classify_comment(comment_text: str) -> str:
    """
    Classify a comment into: question | compliment | complaint | spam | other
    Returns just the label string.
    """
    prompt = (
        f'Classify this Instagram comment into exactly one of these categories: '
        f'question, compliment, complaint, spam, other.\n\n'
        f'Comment: "{comment_text}"\n\n'
        f'Return only the category word, nothing else.'
    )
    response = model.generate_content(prompt)
    label = response.text.strip().lower()
    valid = {"question", "compliment", "complaint", "spam", "other"}
    return label if label in valid else "other"