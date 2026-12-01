"""Persistent job-scout worker.

The worker invokes the existing AgentOrchestrator on a durable interval. It does
not hold job results in memory; the agent saves them through the save_job tool.
"""
import asyncio
import logging
import os

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.bot import Bot
from app.models.conversation import Conversation
from app.models.conversation import ConversationParticipant
from app.services.orchestrator import AgentOrchestrator

logger = logging.getLogger(__name__)

SCOUT_PROMPT = os.getenv(
    "SCOUT_PROMPT",
    "Scout approved public job sources for data science, machine learning, and analytics roles. "
    "Only collect public listings. Extract structured fields and save every relevant listing with save_job. "
    "Do not log in, bypass CAPTCHAs, submit applications, or contact employers."
)


async def ensure_scout_conversation() -> tuple[str, str] | None:
    async with AsyncSessionLocal() as db:
        bot_name = os.getenv("SCOUT_BOT_NAME", "Data Science Job Scout")
        result = await db.execute(select(Bot).where(Bot.name == bot_name))
        bot = result.scalar_one_or_none()
        if bot is None:
            logger.error("Scout bot %r not found; create it through POST /api/scouts/bootstrap", bot_name)
            return None
        conversation_id = os.getenv("SCOUT_CONVERSATION_ID")
        if conversation_id:
            return conversation_id, str(bot.id)
        result = await db.execute(
            select(Conversation).join(ConversationParticipant).where(ConversationParticipant.bot_id == bot.id)
        )
        conversation = result.scalars().first()
        if conversation is None:
            conversation = Conversation(title="Persistent job scouting", is_group=False)
            db.add(conversation)
            await db.flush()
            db.add(ConversationParticipant(conversation_id=conversation.id, bot_id=bot.id))
            await db.commit()
        return str(conversation.id), str(bot.id)


async def run_forever() -> None:
    interval = int(os.getenv("SCOUT_INTERVAL_SECONDS", "21600"))
    enabled = os.getenv("SCOUT_ENABLED", "true").lower() == "true"
    if not enabled:
        logger.info("SCOUT_ENABLED=false; worker is idle")
    while True:
        if enabled:
            target = await ensure_scout_conversation()
            if target:
                conversation_id, _ = target
                try:
                    await AgentOrchestrator().process_message(conversation_id, SCOUT_PROMPT)
                    logger.info("Completed job scout run for conversation %s", conversation_id)
                except Exception:
                    logger.exception("Job scout run failed")
        await asyncio.sleep(interval)


if __name__ == "__main__":
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
    asyncio.run(run_forever())
