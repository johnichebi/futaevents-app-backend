from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from app.core.deps import DB, CurrentUser
from app.models.event import Event
from app.models.rsvp import RSVP
from app.schemas.event import CountOut, EventCreate, EventOut, EventUpdate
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
    query = select(Event, count_sq).where(Event.status == "published")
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
    if not await db.get(Event, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    return CountOut(event_id=event_id, rsvp_count=await rsvp_count(db, event_id))


@router.patch("/{event_id}", response_model=EventOut)
async def update_event(event_id: int, data: EventUpdate, user: CurrentUser, db: DB):
    result = await db.execute(select(Event).where(Event.id == event_id).with_for_update())
    event = result.scalar_one_or_none()
    if not event or event.status != "published":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    if event.host_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the host can edit this event")

    changes = data.model_dump(exclude_unset=True)
    new_capacity = changes.get("capacity", event.capacity)
    if new_capacity is not None and new_capacity < await rsvp_count(db, event_id):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Capacity cannot be lower than the current RSVP count",
        )

    required = {"title", "description", "starts_at", "venue"}
    for key, value in changes.items():
        if value is None and key in required:
            continue
        setattr(event, key, value)

    await db.commit()
    count = await rsvp_count(db, event_id)
    return EventOut.model_validate(event).model_copy(update={"rsvp_count": count})


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_event(event_id: int, user: CurrentUser, db: DB):
    result = await db.execute(select(Event).where(Event.id == event_id).with_for_update())
    event = result.scalar_one_or_none()
    if not event or event.status != "published":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    if event.host_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the host can cancel this event")
    event.status = "cancelled"
    await db.commit()
