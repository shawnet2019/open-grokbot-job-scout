from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.session import get_db
from app.models.bot import Bot
from app.models.conversation import Conversation, ConversationParticipant

router = APIRouter()

SCOUT_TOOLS = ["browser", "filesystem", "save_job"]
SCOUT_PROMPT = (
    "You are a persistent data science job scout. Search only public, approved job pages. "
    "Use browser tools to discover listings, extract structured fields, and call save_job for each relevant listing. "
    "Do not log in, bypass CAPTCHAs, submit applications, send messages, or invent missing fields. "
    "Prefer canonical job URLs and avoid duplicates."
)


@router.post("/bootstrap")
async def bootstrap_scout(db: AsyncSession = Depends(get_db)):
    name = "Data Science Job Scout"
    from sqlalchemy import select
    result = await db.execute(select(Bot).where(Bot.name == name))
    bot = result.scalar_one_or_none()
    if bot is None:
        bot = Bot(name=name, role="job_scout", description="Persistent scout for public data science jobs", system_prompt=SCOUT_PROMPT, llm_provider=settings.LLM_PROVIDER, llm_model=settings.LLM_MODEL, tools_enabled=SCOUT_TOOLS, memory_enabled=True, status="idle")
        db.add(bot)
        await db.flush()
    conversation = Conversation(title="Persistent job scouting", is_group=False)
    db.add(conversation)
    await db.flush()
    db.add(ConversationParticipant(conversation_id=conversation.id, bot_id=bot.id))
    await db.commit()
    return {"bot_id": str(bot.id), "conversation_id": str(conversation.id), "status": "ready"}
