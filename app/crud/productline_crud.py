from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import ProductLine
from app.schemas.productline_schemas import ProductLineCreate, ProductLineUpdate

logger = get_logger(__name__)


def get_productlines_count(db: Session) -> int:
    return get_count_by_table(db, "productlines")


def get_productlines_list(db: Session, skip: int = 0, limit: int = 100) -> list[ProductLine]:
    return db.query(ProductLine).offset(skip).limit(limit).all()


def get_productline(db: Session, product_line: str) -> ProductLine:
    item = db.query(ProductLine).filter(ProductLine.productLine == product_line).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"ProductLine '{product_line}' not found")
    return item


def create_productline(db: Session, data: ProductLineCreate) -> ProductLine:
    item = ProductLine(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create productline failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create productline")


def update_productline(db: Session, product_line: str, data: ProductLineUpdate) -> ProductLine:
    item = get_productline(db, product_line)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item


def delete_productline(db: Session, product_line: str) -> ProductLine:
    item = get_productline(db, product_line)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete productline failed: {exc}")
        raise
