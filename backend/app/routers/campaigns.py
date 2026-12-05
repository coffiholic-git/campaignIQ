from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import analytics, schemas
from ..database import get_db
from ..models import Campaign, Metric

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


def get_or_404(campaign_id: int, db: Session = Depends(get_db)) -> Campaign:
    c = db.get(Campaign, campaign_id)
    if not c:
        raise HTTPException(404, "Campaign not found")
    return c


@router.get("", response_model=list[schemas.CampaignOut])
def list_campaigns(db: Session = Depends(get_db)):
    return db.scalars(select(Campaign).order_by(Campaign.id.desc())).all()


@router.post("", response_model=schemas.CampaignOut, status_code=201)
def create_campaign(data: schemas.CampaignIn, db: Session = Depends(get_db)):
    c = Campaign(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.get("/{campaign_id}")
def get_campaign(c: Campaign = Depends(get_or_404), db: Session = Depends(get_db)):
    return {
        "campaign": schemas.CampaignOut.model_validate(c),
        "totals": analytics.totals(db, c.id),
        "metrics": [schemas.MetricOut.model_validate(m) for m in c.metrics],
    }


@router.put("/{campaign_id}", response_model=schemas.CampaignOut)
def update_campaign(data: schemas.CampaignIn, c: Campaign = Depends(get_or_404), db: Session = Depends(get_db)):
    for key, value in data.model_dump().items():
        setattr(c, key, value)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{campaign_id}", status_code=204)
def delete_campaign(c: Campaign = Depends(get_or_404), db: Session = Depends(get_db)):
    db.delete(c)
    db.commit()


@router.put("/{campaign_id}/metrics", response_model=schemas.MetricOut)
def upsert_metric(data: schemas.MetricIn, c: Campaign = Depends(get_or_404), db: Session = Depends(get_db)):
    """Create the row for a day, or replace it if one already exists."""
    m = db.scalar(select(Metric).where(Metric.campaign_id == c.id, Metric.day == data.day))
    if not m:
        m = Metric(campaign_id=c.id)
        db.add(m)
    for key, value in data.model_dump().items():
        setattr(m, key, value)
    db.commit()
    db.refresh(m)
    return m


@router.delete("/{campaign_id}/metrics/{metric_id}", status_code=204)
def delete_metric(metric_id: int, c: Campaign = Depends(get_or_404), db: Session = Depends(get_db)):
    m = db.get(Metric, metric_id)
    if not m or m.campaign_id != c.id:
        raise HTTPException(404, "Metric not found")
    db.delete(m)
    db.commit()
