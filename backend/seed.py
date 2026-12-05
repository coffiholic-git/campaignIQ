"""Load clearly synthetic demo data. Run from backend/:  python seed.py"""
import random
from datetime import date, timedelta

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Campaign, Customer, Metric

Base.metadata.create_all(engine)
rng = random.Random(42)
with SessionLocal() as db:
    if db.scalar(select(Campaign.id).limit(1)) or db.scalar(select(Customer.id).limit(1)):
        raise SystemExit("The database already has data; nothing changed.")
    start = date.today() - timedelta(days=29)
    specs = [
        ("Winter Sale Emailer", "email", "active", 40000),
        ("Product Launch Social", "social", "active", 90000),
        ("Brand Search Ads", "search", "active", 120000),
        ("Retargeting Banners", "display", "paused", 35000),
        ("How-to Blog Series", "content", "completed", 25000),
    ]
    for name, channel, status, budget in specs:
        c = Campaign(name=name, channel=channel, status=status,
                     budget=budget, start_date=start, objective="Synthetic demo campaign")
        for i in range(30):
            impressions = rng.randint(1500, 9000)
            clicks = int(impressions * rng.uniform(0.01, 0.06))
            conversions = int(clicks * rng.uniform(0.02, 0.09))
            spend = round(budget / 30 * rng.uniform(0.6, 1.0), 2)
            c.metrics.append(Metric(day=start + timedelta(days=i), impressions=impressions,
                                    clicks=clicks, conversions=conversions, spend=spend,
                                    revenue=round(conversions * rng.uniform(250, 700), 2)))
        db.add(c)
    for i in range(1, 36):
        status = rng.choice(["lead", "active", "active", "churned"])
        db.add(Customer(name=f"Demo Customer {i:02d}",
                        email=f"customer{i:02d}@example.com", company=f"Sample Co {i % 7 + 1}",
                        status=status, total_spend=0 if status == "lead" else rng.randint(2000, 60000)))
    db.commit()
    print("Demo data loaded.")
