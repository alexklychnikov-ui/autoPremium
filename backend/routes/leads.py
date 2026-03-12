from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.lead import LeadCRUD
from models.lead_behavior import LeadBehaviorCRUD
from schemas.lead import LeadCreate, LeadUpdate, LeadResponse
from routes.auth import get_current_admin
from models.admin import Admin

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("/", response_model=LeadResponse)
def create_lead(data: LeadCreate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return LeadCRUD.create(db, **data.model_dump())


@router.get("/", response_model=list[LeadResponse])
def list_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return LeadCRUD.get_all(db, skip=skip, limit=limit)


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = LeadCRUD.get_by_id(db, lead_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    return obj


@router.patch("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, data: LeadUpdate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = LeadCRUD.update(db, lead_id, **data.model_dump(exclude_unset=True))
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    return obj


@router.delete("/{lead_id}", status_code=204)
def delete_lead(lead_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    try:
        if not LeadCRUD.delete(db, lead_id):
            raise HTTPException(status_code=404, detail="Lead not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
