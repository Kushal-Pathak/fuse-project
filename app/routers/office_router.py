from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.office_crud import (
    create_office,
    delete_office,
    get_office,
    get_offices_count,
    get_offices_list,
    update_office,
)
from app.database.database import get_db
from app.schemas.office_schemas import OfficeCountResponse, OfficeCreate, OfficeOut, OfficeUpdate

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Offices"])


@router.get("/offices", response_model=list[OfficeOut])
def read_offices(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_offices_list(db, skip, limit)


@router.get("/offices/{officeCode}", response_model=OfficeOut)
def read_office(officeCode: str, db: Session = Depends(get_db)):
    return get_office(db, officeCode)


@router.post("/offices", response_model=OfficeOut, status_code=201)
def create_office_record(data: OfficeCreate, db: Session = Depends(get_db)):
    return create_office(db, data)


@router.put("/offices/{officeCode}", response_model=OfficeOut)
def update_office_record(officeCode: str, data: OfficeUpdate, db: Session = Depends(get_db)):
    return update_office(db, officeCode, data)


@router.delete("/offices/{officeCode}")
def delete_office_record(officeCode: str, db: Session = Depends(get_db)):
    delete_office(db, officeCode)
    return {"detail": f"Office '{officeCode}' deleted successfully"}


@router.get("/offices/count", response_model=OfficeCountResponse)
def read_offices_count(db: Session = Depends(get_db)):
    logger.info("GET /api/offices/count called")
    try:
        count = get_offices_count(db)
        response = OfficeCountResponse.validate_with_logging({"table": "offices", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/offices/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
