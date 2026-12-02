from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from app.core.deps import DB, CurrentUser
from app.models.event import Event
from app.models.rsvp import RSVP
from app.schemas.event import CountOut, EventCreate, EventOut
from app.services.event_service import rsvp_count

router = APIRouter()


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
async def create_event(data: EventCreate, user: CurrentUser, db: DB):
    event = Event(host_id=user.id, **data.model_dump())
    db.add(event)
    await db.commit()
    return EventOut.model_validate(event)


@router.get("", response_model=list[EventOut])
async def list_events(
    db: DB,
    upcoming: bool = True,
    limit: int = Query(20, le=100),
    offset: int = 0,
):
    count_sq = (
        select(func.count()).select_from(RSVP).where(RSVP.event_id == Event.id).scalar_subquery()
    )
    query = select(Event, count_sq)
    if upcoming:
        query = query.where(Event.starts_at >= datetime.now(timezone.utc) - timedelta(hours=6))
    query = query.order_by(Event.starts_at).limit(limit).offset(offset)
    rows = (await db.execute(query)).all()
    return [EventOut.model_validate(e).model_copy(update={"rsvp_count": c}) for e, c in rows]


@router.get("/{event_id}", response_model=EventOut)
async def get_event(event_id: int, db: DB):
    event = await db.get(Event, event_id)
    if not event:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    count = await rsvp_count(db, event_id)
    return EventOut.model_validate(event).model_copy(update={"rsvp_count": count})


@router.get("/{event_id}/count", response_model=CountOut)
async def get_count(event_id: int, db: DB):
    """Lightweight endpoint for polling the live RSVP count."""
    if not await db.get(Event, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    return CountOut(event_id=event_id, rsvp_count=await rsvp_count(db, event_id))
