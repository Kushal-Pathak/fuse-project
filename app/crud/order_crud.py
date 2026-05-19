from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import Order, OrderDetail
from app.schemas.order_schemas import OrderCreate, OrderUpdate

logger = get_logger(__name__)


def get_orders_count(db: Session) -> int:
    return get_count_by_table(db, "orders")


def get_orders_list(db: Session, skip: int = 0, limit: int = 100) -> list[Order]:
    return db.query(Order).offset(skip).limit(limit).all()


def get_order(db: Session, order_number: int) -> Order:
    item = db.query(Order).filter(Order.orderNumber == order_number).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Order '{order_number}' not found")
    return item


def create_order(db: Session, data: OrderCreate) -> Order:
    item = Order(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create order failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create order due to invalid foreign key or duplicate key")


def update_order(db: Session, order_number: int, data: OrderUpdate) -> Order:
    item = get_order(db, order_number)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Update order failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not update order due to invalid foreign key")


def delete_order(db: Session, order_number: int) -> Order:
    item = get_order(db, order_number)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete order failed: {exc}")
        raise


def get_order_orderdetails(db: Session, order_number: int) -> list[OrderDetail]:
    get_order(db, order_number)
    return db.query(OrderDetail).filter(OrderDetail.orderNumber == order_number).all()
