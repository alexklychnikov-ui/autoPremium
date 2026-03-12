from typing import Optional

from pydantic import BaseModel


class BehaviorMetricCreate(BaseModel):
    application_id: int = 0
    time_on_page: int = 0
    buttons_clicked: str = ""
    cursor_positions: str = ""
    return_frequency: int = 0


class BehaviorMetricUpdate(BaseModel):
    application_id: Optional[int] = None
    time_on_page: Optional[int] = None
    buttons_clicked: Optional[str] = None
    cursor_positions: Optional[str] = None
    return_frequency: Optional[int] = None


class BehaviorMetricResponse(BaseModel):
    id: int
    application_id: int
    time_on_page: int
    buttons_clicked: Optional[str]
    cursor_positions: Optional[str]
    return_frequency: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
