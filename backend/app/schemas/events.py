"""Typed schemas for persisted run events."""

from datetime import datetime

from pydantic import BaseModel

from app.domain.enums import EventType


class RunEvent(BaseModel):
    sequence: int
    run_id: str
    event_type: EventType
    payload: dict[str, object]
    created_at: datetime
