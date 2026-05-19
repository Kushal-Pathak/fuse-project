from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import Payment
from app.schemas.payment_schemas import PaymentCreate, PaymentUpdate

logger = get_logger(__name__)


def get_payments_count(db: Session) -> int:
    return get_count_by_table(db, "payments")


def get_payments_list(db: Session, skip: int = 0, limit: int = 100) -> list[Payment]:
    return db.query(Payment).offset(skip).limit(limit).all()


def get_payment(db: Session, customer_number: int, check_number: str) -> Payment:
    item = db.query(Payment).filter(
        Payment.customerNumber == customer_number,
        Payment.checkNumber == check_number,
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Payment '{customer_number}/{check_number}' not found")
    return item


def create_payment(db: Session, data: PaymentCreate) -> Payment:
    item = Payment(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create payment failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create payment due to invalid foreign key or duplicate key")


def update_payment(db: Session, customer_number: int, check_number: str, data: PaymentUpdate) -> Payment:
    item = get_payment(db, customer_number, check_number)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item


def delete_payment(db: Session, customer_number: int, check_number: str) -> Payment:
    item = get_payment(db, customer_number, check_number)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete payment failed: {exc}")
        raise
