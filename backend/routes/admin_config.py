from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.admin_config import AdminConfigCRUD
from schemas.admin_config import AdminConfigCreate, AdminConfigUpdate, AdminConfigResponse

router = APIRouter(prefix="/admin-config", tags=["admin-config"])


@router.post("/", response_model=AdminConfigResponse)
def create_admin_config(data: AdminConfigCreate, db: Session = Depends(get_db)):
    existing = AdminConfigCRUD.get_by_key(db, data.key)
    if existing:
        raise HTTPException(status_code=400, detail=f"Config with key '{data.key}' already exists")
    return AdminConfigCRUD.create(db, **data.model_dump())


@router.get("/", response_model=list[AdminConfigResponse])
def list_admin_configs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return AdminConfigCRUD.get_all(db, skip=skip, limit=limit)


@router.get("/key/{key}", response_model=AdminConfigResponse)
def get_admin_config_by_key(key: str, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.get_by_key(db, key)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return obj


@router.get("/{config_id}", response_model=AdminConfigResponse)
def get_admin_config(config_id: int, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.get_by_id(db, config_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return obj


@router.patch("/{config_id}", response_model=AdminConfigResponse)
def update_admin_config(config_id: int, data: AdminConfigUpdate, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.update(db, config_id, **data.model_dump(exclude_unset=True))
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    return obj


@router.patch("/key/{key}", response_model=AdminConfigResponse)
def update_admin_config_by_key(key: str, data: AdminConfigUpdate, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.get_by_key(db, key)
    if not obj:
        raise HTTPException(status_code=404, detail="Config not found")
    updates = data.model_dump(exclude_unset=True)
    if updates:
        obj = AdminConfigCRUD.update(db, obj.id, **updates)
    return obj


@router.delete("/{config_id}", status_code=204)
def delete_admin_config(config_id: int, db: Session = Depends(get_db)):
    if not AdminConfigCRUD.delete(db, config_id):
        raise HTTPException(status_code=404, detail="Config not found")
