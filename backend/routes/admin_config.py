import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from core.database import get_db
from models.admin_config import AdminConfigCRUD, AdminConfig
from models.lead import Lead
from models.admin import Admin
from schemas.admin_config import AdminConfigCreate, AdminConfigUpdate, AdminConfigResponse
from routes.auth import get_current_admin

router = APIRouter(prefix="/admin-config", tags=["admin-config"])

KEY_TO_LEAD_FIELDS = {
    "services": ["business_niche", "task_type", "product_interest"],
    "task_types": ["task_type"],
    "company_sizes": ["company_size", "business_size"],
    "contact_methods": ["preferred_contact_method", "contact_method"],
    "budget_ranges": ["budget"],
}


def _is_config_used_in_leads(db, config: AdminConfig) -> bool:
    try:
        val = json.loads(config.value)
    except (json.JSONDecodeError, TypeError):
        return False
    key = config.key
    fields = KEY_TO_LEAD_FIELDS.get(key)
    if not fields:
        return False
    if key == "budget_ranges":
        if not isinstance(val, list):
            return False
        for item in val:
            if isinstance(item, dict) and "min" in item and "max" in item:
                budget_str = f"{item['min']}-{item['max']}"
                for f in fields:
                    if db.query(Lead).filter(getattr(Lead, f) == budget_str).first():
                        return True
        return False
    if isinstance(val, list):
        values = [str(v) for v in val if v is not None]
    else:
        values = [str(val)]
    if not values:
        return False
    conditions = []
    for f in fields:
        for v in values:
            conditions.append(getattr(Lead, f) == v)
    return db.query(Lead).filter(or_(*conditions)).first() is not None


@router.post("/", response_model=AdminConfigResponse)
def create_admin_config(data: AdminConfigCreate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    existing = AdminConfigCRUD.get_by_key(db, data.key)
    if existing:
        raise HTTPException(status_code=400, detail=f"Config with key '{data.key}' already exists")
    return AdminConfigCRUD.create(db, **data.model_dump())


@router.get("/", response_model=list[AdminConfigResponse])
def list_admin_configs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    return AdminConfigCRUD.get_all(db, skip=skip, limit=limit)


@router.get("/key/{key}", response_model=AdminConfigResponse)
def get_admin_config_by_key(key: str, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.get_by_key(db, key)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return obj


@router.get("/{config_id}/used-in-leads")
def check_config_used_in_leads(config_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = AdminConfigCRUD.get_by_id(db, config_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return {"used": _is_config_used_in_leads(db, obj)}


@router.get("/{config_id}", response_model=AdminConfigResponse)
def get_admin_config(config_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = AdminConfigCRUD.get_by_id(db, config_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return obj


@router.patch("/{config_id}", response_model=AdminConfigResponse)
def update_admin_config(config_id: int, data: AdminConfigUpdate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    try:
        updates = data.model_dump(exclude_unset=True)
        if not updates:
            obj = AdminConfigCRUD.get_by_id(db, config_id)
            if not obj:
                raise HTTPException(status_code=404, detail="Config not found")
            return obj
        obj = AdminConfigCRUD.update(db, config_id, **updates)
        if not obj:
            raise HTTPException(status_code=404, detail="Config not found")
        return obj
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/key/{key}", response_model=AdminConfigResponse)
def update_admin_config_by_key(key: str, data: AdminConfigUpdate, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    obj = AdminConfigCRUD.get_by_key(db, key)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    updates = data.model_dump(exclude_unset=True)
    if updates:
        obj = AdminConfigCRUD.update(db, obj.id, **updates)
    return obj


@router.delete("/{config_id}", status_code=204)
def delete_admin_config(config_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    if not AdminConfigCRUD.delete(db, config_id):
        raise HTTPException(status_code=404, detail="Config not found")
