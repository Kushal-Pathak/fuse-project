from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.employee_crud import (
    create_employee,
    delete_employee,
    get_employee,
    get_employees_count,
    get_employees_list,
    update_employee,
)
from app.database.database import get_db
from app.schemas.employee_schemas import EmployeeCountResponse, EmployeeCreate, EmployeeOut, EmployeeUpdate

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Employees"])


@router.get("/employees", response_model=list[EmployeeOut])
def read_employees(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_employees_list(db, skip, limit)


@router.get("/employees/{employeeNumber}", response_model=EmployeeOut)
def read_employee(employeeNumber: int, db: Session = Depends(get_db)):
    return get_employee(db, employeeNumber)


@router.post("/employees", response_model=EmployeeOut, status_code=201)
def create_employee_record(data: EmployeeCreate, db: Session = Depends(get_db)):
    return create_employee(db, data)


@router.put("/employees/{employeeNumber}", response_model=EmployeeOut)
def update_employee_record(employeeNumber: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    return update_employee(db, employeeNumber, data)


@router.delete("/employees/{employeeNumber}")
def delete_employee_record(employeeNumber: int, db: Session = Depends(get_db)):
    delete_employee(db, employeeNumber)
    return {"detail": f"Employee '{employeeNumber}' deleted successfully"}


@router.get("/employees/count", response_model=EmployeeCountResponse)
def read_employees_count(db: Session = Depends(get_db)):
    logger.info("GET /api/employees/count called")
    try:
        count = get_employees_count(db)
        response = EmployeeCountResponse.validate_with_logging({"table": "employees", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/employees/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
