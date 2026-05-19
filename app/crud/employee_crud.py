from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.common_crud import get_count_by_table
from app.schema.models import Employee
from app.schemas.employee_schemas import EmployeeCreate, EmployeeUpdate

logger = get_logger(__name__)


def get_employees_count(db: Session) -> int:
    return get_count_by_table(db, "employees")


def get_employees_list(db: Session, skip: int = 0, limit: int = 100) -> list[Employee]:
    return db.query(Employee).offset(skip).limit(limit).all()


def get_employee(db: Session, employee_number: int) -> Employee:
    item = db.query(Employee).filter(Employee.employeeNumber == employee_number).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Employee '{employee_number}' not found")
    return item


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    item = Employee(**data.model_dump())
    db.add(item)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Create employee failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not create employee due to invalid foreign key or duplicate key")


def update_employee(db: Session, employee_number: int, data: EmployeeUpdate) -> Employee:
    item = get_employee(db, employee_number)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    try:
        db.commit(); db.refresh(item); return item
    except IntegrityError as exc:
        db.rollback(); logger.error(f"Update employee failed: {exc}")
        raise HTTPException(status_code=422, detail="Could not update employee due to invalid foreign key")


def delete_employee(db: Session, employee_number: int) -> Employee:
    item = get_employee(db, employee_number)
    try:
        db.delete(item); db.commit(); return item
    except SQLAlchemyError as exc:
        db.rollback(); logger.error(f"Delete employee failed: {exc}")
        raise
