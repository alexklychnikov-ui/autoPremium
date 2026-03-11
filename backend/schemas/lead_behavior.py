from typing import Optional

from pydantic import BaseModel


class LeadBehaviorBase(BaseModel):
    time_on_page_seconds: Optional[int] = 0
    buttons_clicked: Optional[str] = None
    cursor_hover_locations: Optional[str] = None
    return_frequency: Optional[int] = 0


class LeadBehaviorCreate(LeadBehaviorBase):
    lead_id: int


class LeadBehaviorUpdate(BaseModel):
    time_on_page_seconds: Optional[int] = None
    buttons_clicked: Optional[str] = None
    cursor_hover_locations: Optional[str] = None
    return_frequency: Optional[int] = None


class LeadBehaviorResponse(LeadBehaviorBase):
    id: int
    lead_id: int

    class Config:
        from_attributes = True
