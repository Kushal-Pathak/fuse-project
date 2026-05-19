from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import OrderDetail
from app.schemas.orderdetail_schemas import OrderDetailCreate, OrderDetailUpdate

logger = get_logger(__name__)


def get_orderdetails_count(db: Session) -> int:
    return get_count_by_table(db, "orderdetails")


def get_orderdetails_list(db: Session, skip: int = 0, limit: int = 100) -> list[OrderDetail]:
    return db.query(OrderDetail).offset(skip).limit(limit).all()


def get_orderdetail(db: Session, order_number: int, product_code: str) -> OrderDetail:
    item = db.query(OrderDetail).filter(
        OrderDetail.orderNumber == order_number,
        OrderDetail.productCode == product_code,
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"OrderDetail '{order_number}/{product_code}' not found")
    return item


def create_orderdetail(db: Session, data: OrderDetailCreate) -> OrderDetail:
    item = OrderDetail(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create orderdetail failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create orderdetail due to invalid foreign key or duplicate key")


def update_orderdetail(db: Session, order_number: int, product_code: str, data: OrderDetailUpdate) -> OrderDetail:
    item = get_orderdetail(db, order_number, product_code)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item


def delete_orderdetail(db: Session, order_number: int, product_code: str) -> OrderDetail:
    item = get_orderdetail(db, order_number, product_code)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete orderdetail failed: {exc}")
        raise
