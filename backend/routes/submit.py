from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.lead import LeadCRUD
from models.lead_behavior import LeadBehaviorCRUD
from schemas.lead import LeadCreate
from schemas.lead_behavior import LeadBehaviorBase

router = APIRouter(prefix="/submit", tags=["submit"])


class LeadWithBehavior(LeadCreate):
    behavior: LeadBehaviorBase | None = None


@router.post("/")
def submit_lead(data: LeadWithBehavior, db: Session = Depends(get_db)):
    lead_data = data.model_dump(exclude={"behavior"})
    lead = LeadCRUD.create(db, **lead_data)
    if data.behavior:
        LeadBehaviorCRUD.create(db, lead_id=lead.id, **data.behavior.model_dump())
    return {"id": lead.id, "status": "created"}
