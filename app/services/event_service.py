from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.rsvp import RSVP


async def rsvp_count(db: AsyncSession, event_id: int) -> int:
    result = await db.execute(select(func.count()).select_from(RSVP).where(RSVP.event_id == event_id))
    return result.scalar_one()
