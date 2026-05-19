from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import Office
from app.schemas.office_schemas import OfficeCreate, OfficeUpdate

logger = get_logger(__name__)


def get_offices_count(db: Session) -> int:
    return get_count_by_table(db, "offices")


def get_offices_list(db: Session, skip: int = 0, limit: int = 100) -> list[Office]:
    return db.query(Office).offset(skip).limit(limit).all()


def get_office(db: Session, office_code: str) -> Office:
    item = db.query(Office).filter(Office.officeCode == office_code).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Office '{office_code}' not found")
    return item


def create_office(db: Session, data: OfficeCreate) -> Office:
    item = Office(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create office failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create office")


def update_office(db: Session, office_code: str, data: OfficeUpdate) -> Office:
    item = get_office(db, office_code)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit(); db.refresh(item)
    return item


def delete_office(db: Session, office_code: str) -> Office:
    item = get_office(db, office_code)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete office failed: {exc}")
        raise
