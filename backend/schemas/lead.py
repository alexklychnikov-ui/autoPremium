from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class LeadBase(BaseModel):
    name: str
    surname: str
    patronymic: Optional[str] = None
    business_info: Optional[str] = None
    budget: Optional[str] = None
    contact_method: Optional[str] = None
    comments: Optional[str] = None
    business_niche: Optional[str] = None
    company_size: Optional[str] = None
    task_volume: Optional[str] = None
    role: Optional[str] = None
    business_size: Optional[str] = None
    need_volume: Optional[str] = None
    deadline: Optional[str] = None
    task_type: Optional[str] = None
    product_interest: Optional[str] = None
    preferred_contact_method: Optional[str] = None
    convenient_time: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    patronymic: Optional[str] = None
    business_info: Optional[str] = None
    budget: Optional[str] = None
    contact_method: Optional[str] = None
    comments: Optional[str] = None
    business_niche: Optional[str] = None
    company_size: Optional[str] = None
    task_volume: Optional[str] = None
    role: Optional[str] = None
    business_size: Optional[str] = None
    need_volume: Optional[str] = None
    deadline: Optional[str] = None
    task_type: Optional[str] = None
    product_interest: Optional[str] = None
    preferred_contact_method: Optional[str] = None
    convenient_time: Optional[str] = None


class LeadResponse(LeadBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
