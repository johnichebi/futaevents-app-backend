from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.deps import DB, CurrentUser
from app.models.bookmark import Bookmark
from app.models.event import Event
from app.schemas.event import EventOut

router = APIRouter()


@router.post("/events/{event_id}/bookmark", status_code=status.HTTP_204_NO_CONTENT)
async def add_bookmark(event_id: int, user: CurrentUser, db: DB):
    if not await db.get(Event, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    db.add(Bookmark(user_id=user.id, event_id=event_id))
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()  # already bookmarked; treat as success


@router.delete("/events/{event_id}/bookmark", status_code=status.HTTP_204_NO_CONTENT)
async def remove_bookmark(event_id: int, user: CurrentUser, db: DB):
    bookmark = await db.get(Bookmark, (user.id, event_id))
    if bookmark:
        await db.delete(bookmark)
        await db.commit()


@router.get("/me/bookmarks", response_model=list[EventOut])
async def my_bookmarks(user: CurrentUser, db: DB):
    result = await db.execute(
        select(Event).join(Bookmark, Bookmark.event_id == Event.id).where(Bookmark.user_id == user.id)
    )
    return result.scalars().all()
