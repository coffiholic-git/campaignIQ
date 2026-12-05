"""All dashboard numbers are computed here from stored metric rows."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Campaign, Metric

FIELDS = ("impressions", "clicks", "conversions", "spend", "revenue")
SUMS = [func.coalesce(func.sum(getattr(Metric, f)), 0).label(f) for f in FIELDS]


def ratio(a: float, b: float, scale: float = 1) -> float | None:
    return round(a / b * scale, 2) if b else None


def kpis(row) -> dict:
    d = {f: float(getattr(row, f)) for f in FIELDS}
    d["ctr"] = ratio(d["clicks"], d["impressions"], 100)           # %
    d["conversion_rate"] = ratio(d["conversions"], d["clicks"], 100)  # %
    d["cpc"] = ratio(d["spend"], d["clicks"])
    d["cpa"] = ratio(d["spend"], d["conversions"])
    d["roi"] = ratio(d["revenue"] - d["spend"], d["spend"], 100)   # %
    return d


def _scoped(query, campaign_id: int | None):
    return query.where(Metric.campaign_id == campaign_id) if campaign_id else query


def totals(db: Session, campaign_id: int | None = None) -> dict:
    return kpis(db.execute(_scoped(select(*SUMS).select_from(Metric), campaign_id)).one())


def daily(db: Session, campaign_id: int | None = None) -> list[dict]:
    q = _scoped(select(Metric.day, *SUMS).select_from(Metric), campaign_id)
    rows = db.execute(q.group_by(Metric.day).order_by(Metric.day)).all()
    return [{"day": r.day.isoformat(), **kpis(r)} for r in rows]


def by_channel(db: Session) -> list[dict]:
    q = select(Campaign.channel, *SUMS).select_from(Metric).join(Campaign, Metric.campaign_id == Campaign.id)
    rows = db.execute(q.group_by(Campaign.channel).order_by(Campaign.channel)).all()
    return [{"channel": r.channel, **kpis(r)} for r in rows]


def by_campaign(db: Session) -> list[dict]:
    q = (
        select(Campaign.id, Campaign.name, Campaign.status, Campaign.budget, *SUMS)
        .outerjoin(Metric, Metric.campaign_id == Campaign.id)
        .group_by(Campaign.id)
        .order_by(func.coalesce(func.sum(Metric.revenue), 0).desc(), Campaign.id)
    )
    return [
        {"id": r.id, "name": r.name, "status": r.status, "budget": float(r.budget), **kpis(r)}
        for r in db.execute(q).all()
    ]
