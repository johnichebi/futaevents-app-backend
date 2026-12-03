from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str
    starts_at: datetime
    ends_at: datetime | None = None
    venue: str = Field(min_length=1, max_length=255)
    contact: str | None = None
    flyer_url: str | None = None
    capacity: int | None = Field(default=None, gt=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    title: str
    description: str
    starts_at: datetime
    ends_at: datetime | None
    venue: str
    contact: str | None
    flyer_url: str | None
    capacity: int | None
    status: str
    rsvp_count: int = 0


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    contact: str | None = None
    flyer_url: str | None = None
    capacity: int | None = Field(default=None, gt=0)


class CountOut(BaseModel):
    event_id: int
    rsvp_count: int
