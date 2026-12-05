from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..models import Customer

router = APIRouter(prefix="/api/customers", tags=["customers"])


def get_or_404(customer_id: int, db: Session = Depends(get_db)) -> Customer:
    c = db.get(Customer, customer_id)
    if not c:
        raise HTTPException(404, "Customer not found")
    return c


def _save(db: Session, customer: Customer, data: schemas.CustomerIn) -> Customer:
    for key, value in data.model_dump().items():
        setattr(customer, key, value)
    customer.email = customer.email.lower()
    db.add(customer)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A customer with this email already exists")
    db.refresh(customer)
    return customer


@router.get("")
def list_customers(
    search: str = Query("", max_length=100),
    status: schemas.CustomerStatus | None = None,
    page: int = Query(1, ge=1, le=100000),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    filters = []
    if status:
        filters.append(Customer.status == status)
    if search:
        filters.append(or_(*[
            col.icontains(search, autoescape=True)
            for col in (Customer.name, Customer.email, Customer.company)
        ]))
    total = db.scalar(select(func.count(Customer.id)).where(*filters))
    rows = db.scalars(
        select(Customer).where(*filters).order_by(Customer.id.desc())
        .offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {"total": total, "items": [schemas.CustomerOut.model_validate(r) for r in rows]}


@router.post("", response_model=schemas.CustomerOut, status_code=201)
def create_customer(data: schemas.CustomerIn, db: Session = Depends(get_db)):
    return _save(db, Customer(), data)


@router.put("/{customer_id}", response_model=schemas.CustomerOut)
def update_customer(data: schemas.CustomerIn, c: Customer = Depends(get_or_404), db: Session = Depends(get_db)):
    return _save(db, c, data)


@router.delete("/{customer_id}", status_code=204)
def delete_customer(c: Customer = Depends(get_or_404), db: Session = Depends(get_db)):
    db.delete(c)
    db.commit()
