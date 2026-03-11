from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AdminConfigBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None


class AdminConfigCreate(AdminConfigBase):
    pass


class AdminConfigUpdate(BaseModel):
    value: Optional[str] = None
    description: Optional[str] = None


class AdminConfigResponse(AdminConfigBase):
    id: int
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
