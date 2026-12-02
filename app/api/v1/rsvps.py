from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.deps import DB, CurrentUser
from app.models.event import Event
from app.models.rsvp import RSVP
from app.schemas.event import EventOut

router = APIRouter()


@router.post("/events/{event_id}/rsvp", status_code=status.HTTP_204_NO_CONTENT)
async def rsvp(event_id: int, user: CurrentUser, db: DB):
    if not await db.get(Event, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    db.add(RSVP(user_id=user.id, event_id=event_id))
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()  # already RSVPed; treat as success


@router.delete("/events/{event_id}/rsvp", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_rsvp(event_id: int, user: CurrentUser, db: DB):
    existing = await db.get(RSVP, (user.id, event_id))
    if existing:
        await db.delete(existing)
        await db.commit()


@router.get("/me/rsvps", response_model=list[EventOut])
async def my_rsvps(user: CurrentUser, db: DB):
    result = await db.execute(
        select(Event).join(RSVP, RSVP.event_id == Event.id).where(RSVP.user_id == user.id).order_by(Event.starts_at)
    )
    return result.scalars().all()
