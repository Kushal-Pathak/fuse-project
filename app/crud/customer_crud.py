from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import Customer, Order, Payment
from app.schemas.customer_schemas import CustomerCreate, CustomerUpdate

logger = get_logger(__name__)


def get_customers_count(db: Session) -> int:
    return get_count_by_table(db, "customers")


def get_customers_list(db: Session, skip: int = 0, limit: int = 100) -> list[Customer]:
    logger.info(f"Listing customers skip={skip}, limit={limit}")
    return db.query(Customer).offset(skip).limit(limit).all()


def get_customer(db: Session, customer_number: int) -> Customer:
    customer = db.query(Customer).filter(Customer.customerNumber == customer_number).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_number}' not found")
    return customer


def create_customer(db: Session, data: CustomerCreate) -> Customer:
    customer = Customer(**data.model_dump())
    db.add(customer)
    try:
        db.commit()
        db.refresh(customer)
        return customer
    except IntegrityError as exc:
        db.rollback()
        logger.error(f"Failed creating customer {data.customerNumber}: {exc}")
        raise HTTPException(status_code=422, detail="Could not create customer due to invalid foreign key or duplicate key")


def update_customer(db: Session, customer_number: int, data: CustomerUpdate) -> Customer:
    customer = get_customer(db, customer_number)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, key, value)
    try:
        db.commit()
        db.refresh(customer)
        return customer
    except IntegrityError as exc:
        db.rollback()
        logger.error(f"Failed updating customer {customer_number}: {exc}")
        raise HTTPException(status_code=422, detail="Could not update customer due to invalid foreign key")


def delete_customer(db: Session, customer_number: int) -> Customer:
    customer = get_customer(db, customer_number)
    try:
        db.delete(customer)
        db.commit()
        return customer
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(f"Failed deleting customer {customer_number}: {exc}")
        raise


def get_customer_orders(db: Session, customer_number: int) -> list[Order]:
    get_customer(db, customer_number)
    return db.query(Order).filter(Order.customerNumber == customer_number).all()


def get_customer_payments(db: Session, customer_number: int) -> list[Payment]:
    get_customer(db, customer_number)
    return db.query(Payment).filter(Payment.customerNumber == customer_number).all()
