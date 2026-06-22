"""Input schemas for Vote create/update."""
from typing import Optional
from datetime import date
from pydantic import BaseModel


class VoteCreate(BaseModel):
    politician_id: int
    projeto: Optional[str]
    voto: Optional[str]
    data: Optional[date]


class VoteUpdate(BaseModel):
    projeto: Optional[str]
    voto: Optional[str]
    data: Optional[date]
