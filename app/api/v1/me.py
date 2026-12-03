from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.deps import DB, CurrentUser
from app.models.event import Event
from app.models.rsvp import RSVP
from app.schemas.event import EventOut

router = APIRouter()


@router.get("/me/events", response_model=list[EventOut])
async def my_events(user: CurrentUser, db: DB):
    count_sq = (
        select(func.count())
        .select_from(RSVP)
        .where(RSVP.event_id == Event.id)
        .scalar_subquery()
    )
    result = await db.execute(
        select(Event, count_sq)
        .where(Event.host_id == user.id)
        .order_by(Event.starts_at)
    )
    return [
        EventOut.model_validate(event).model_copy(update={"rsvp_count": count})
        for event, count in result.all()
    ]
