"""Schemas for search responses."""
from typing import Optional
from pydantic import BaseModel


class SearchItem(BaseModel):
    type: str
    id: int
    title: str
    subtitle: Optional[str]

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    items: list[SearchItem]

    model_config = {"from_attributes": True}
