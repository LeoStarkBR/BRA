"""Schemas for politician timeline events."""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class TimelineEvent(BaseModel):
    date: date
    type: str
    title: str
    details: Optional[str]

    model_config = {"from_attributes": True}


class TimelineList(BaseModel):
    items: list[TimelineEvent]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
