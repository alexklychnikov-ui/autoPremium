from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.lead_behavior import LeadBehaviorCRUD
from models.admin import Admin
from schemas.lead_behavior import LeadBehaviorCreate, LeadBehaviorUpdate, LeadBehaviorResponse
from routes.auth import get_current_admin

router = APIRouter(prefix="/lead-behaviors", tags=["lead-behaviors"])


@router.post("/", response_model=LeadBehaviorResponse)
def create_lead_behavior(data: LeadBehaviorCreate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return LeadBehaviorCRUD.create(db, **data.model_dump())


@router.get("/", response_model=list[LeadBehaviorResponse])
def list_lead_behaviors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return LeadBehaviorCRUD.get_all(db, skip=skip, limit=limit)


@router.get("/{behavior_id}", response_model=LeadBehaviorResponse)
def get_lead_behavior(behavior_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = LeadBehaviorCRUD.get_by_id(db, behavior_id)
    if not obj:
        raise HTTPException(status_code=404, detail="LeadBehavior not found")
    return obj


@router.get("/by-lead/{lead_id}", response_model=LeadBehaviorResponse)
def get_lead_behavior_by_lead(lead_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = LeadBehaviorCRUD.get_by_lead_id(db, lead_id)
    if not obj:
        raise HTTPException(status_code=404, detail="LeadBehavior not found")
    return obj


@router.patch("/{behavior_id}", response_model=LeadBehaviorResponse)
def update_lead_behavior(behavior_id: int, data: LeadBehaviorUpdate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = LeadBehaviorCRUD.update(db, behavior_id, **data.model_dump(exclude_unset=True))
    if not obj:
        raise HTTPException(status_code=404, detail="LeadBehavior not found")
    return obj


@router.delete("/{behavior_id}", status_code=204)
def delete_lead_behavior(behavior_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    if not LeadBehaviorCRUD.delete(db, behavior_id):
        raise HTTPException(status_code=404, detail="LeadBehavior not found")
