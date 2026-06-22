from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class AlertRead(BaseModel):
    id: int
    politician_id: Optional[int] = None
    tipo: str
    mensagem: str
    data: datetime
    created_at: datetime

    model_config = {"from_attributes": True}

class AlertList(BaseModel):
    items: List[AlertRead]
    total: int
    page: int
    size: int
