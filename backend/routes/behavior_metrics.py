import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.database import get_db
from models.behavior_metric import BehaviorMetric
from schemas.behavior_metric import BehaviorMetricCreate, BehaviorMetricUpdate, BehaviorMetricResponse

router = APIRouter(prefix="/behavior-metrics", tags=["behavior-metrics"])


@router.post("/", response_model=dict)
def create_behavior_metric(data: BehaviorMetricCreate, db: Session = Depends(get_db)):
    obj = BehaviorMetric(
        application_id=data.application_id,
        time_on_page=data.time_on_page,
        buttons_clicked=data.buttons_clicked,
        cursor_positions=data.cursor_positions,
        return_frequency=data.return_frequency,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return {"id": obj.id}


@router.get("/", response_model=list[BehaviorMetricResponse])
def list_behavior_metrics(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    application_id: int | None = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(BehaviorMetric)
    if application_id is not None:
        q = q.filter(BehaviorMetric.application_id == application_id)
    items = q.order_by(BehaviorMetric.created_at.desc()).offset(skip).limit(limit).all()
    return [
        BehaviorMetricResponse(
            id=x.id,
            application_id=x.application_id,
            time_on_page=x.time_on_page,
            buttons_clicked=x.buttons_clicked,
            cursor_positions=x.cursor_positions,
            return_frequency=x.return_frequency,
            created_at=x.created_at.isoformat() if x.created_at else None,
        )
        for x in items
    ]


@router.get("/heatmap/aggregate")
def get_heatmap_aggregate(
    application_id: int | None = Query(None),
    limit: int = Query(10000, ge=1, le=100000),
    db: Session = Depends(get_db),
):
    q = db.query(BehaviorMetric).filter(BehaviorMetric.cursor_positions.isnot(None))
    if application_id is not None:
        q = q.filter(BehaviorMetric.application_id == application_id)
    items = q.order_by(BehaviorMetric.created_at.desc()).limit(limit).all()
    all_positions = []
    for x in items:
        if x.cursor_positions:
            try:
                arr = json.loads(x.cursor_positions)
                if isinstance(arr, list):
                    all_positions.extend(arr)
            except (json.JSONDecodeError, TypeError):
                pass
    return {"cursor_positions": all_positions, "count": len(all_positions)}


@router.get("/application/{application_id}", response_model=list[BehaviorMetricResponse])
def get_behavior_metrics_by_application(
    application_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    items = (
        db.query(BehaviorMetric)
        .filter(BehaviorMetric.application_id == application_id)
        .order_by(BehaviorMetric.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        BehaviorMetricResponse(
            id=x.id,
            application_id=x.application_id,
            time_on_page=x.time_on_page,
            buttons_clicked=x.buttons_clicked,
            cursor_positions=x.cursor_positions,
            return_frequency=x.return_frequency,
            created_at=x.created_at.isoformat() if x.created_at else None,
        )
        for x in items
    ]


@router.put("/application/{application_id}", response_model=dict)
def update_behavior_metrics_by_application(
    application_id: int,
    data: BehaviorMetricUpdate,
    db: Session = Depends(get_db),
):
    updated = (
        db.query(BehaviorMetric)
        .filter(BehaviorMetric.application_id == application_id)
        .update(data.model_dump(exclude_unset=True), synchronize_session=False)
    )
    db.commit()
    return {"updated": updated}


@router.get("/{metrics_id}", response_model=BehaviorMetricResponse)
def get_behavior_metric(metrics_id: int, db: Session = Depends(get_db)):
    obj = db.query(BehaviorMetric).filter(BehaviorMetric.id == metrics_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Behavior metric not found")
    return BehaviorMetricResponse(
        id=obj.id,
        application_id=obj.application_id,
        time_on_page=obj.time_on_page,
        buttons_clicked=obj.buttons_clicked,
        cursor_positions=obj.cursor_positions,
        return_frequency=obj.return_frequency,
        created_at=obj.created_at.isoformat() if obj.created_at else None,
    )


@router.put("/{metrics_id}", response_model=BehaviorMetricResponse)
def update_behavior_metric(metrics_id: int, data: BehaviorMetricUpdate, db: Session = Depends(get_db)):
    obj = db.query(BehaviorMetric).filter(BehaviorMetric.id == metrics_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Behavior metric not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return BehaviorMetricResponse(
        id=obj.id,
        application_id=obj.application_id,
        time_on_page=obj.time_on_page,
        buttons_clicked=obj.buttons_clicked,
        cursor_positions=obj.cursor_positions,
        return_frequency=obj.return_frequency,
        created_at=obj.created_at.isoformat() if obj.created_at else None,
    )


@router.delete("/{metrics_id}", status_code=204)
def delete_behavior_metric(metrics_id: int, db: Session = Depends(get_db)):
    obj = db.query(BehaviorMetric).filter(BehaviorMetric.id == metrics_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Behavior metric not found")
    db.delete(obj)
    db.commit()
    return None
