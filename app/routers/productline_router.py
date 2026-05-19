from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.productline_crud import (
    create_productline,
    delete_productline,
    get_productline,
    get_productlines_count,
    get_productlines_list,
    update_productline,
)
from app.database.database import get_db
from app.schemas.productline_schemas import (
    ProductLineCountResponse,
    ProductLineCreate,
    ProductLineOut,
    ProductLineUpdate,
)

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["ProductLines"])


@router.get("/productlines", response_model=list[ProductLineOut])
def read_productlines(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_productlines_list(db, skip, limit)


@router.get("/productlines/{productLine}", response_model=ProductLineOut)
def read_productline(productLine: str, db: Session = Depends(get_db)):
    return get_productline(db, productLine)


@router.post("/productlines", response_model=ProductLineOut, status_code=201)
def create_productline_record(data: ProductLineCreate, db: Session = Depends(get_db)):
    return create_productline(db, data)


@router.put("/productlines/{productLine}", response_model=ProductLineOut)
def update_productline_record(productLine: str, data: ProductLineUpdate, db: Session = Depends(get_db)):
    return update_productline(db, productLine, data)


@router.delete("/productlines/{productLine}")
def delete_productline_record(productLine: str, db: Session = Depends(get_db)):
    delete_productline(db, productLine)
    return {"detail": f"ProductLine '{productLine}' deleted successfully"}


@router.get("/productlines/count", response_model=ProductLineCountResponse)
def read_productlines_count(db: Session = Depends(get_db)):
    logger.info("GET /api/productlines/count called")
    try:
        count = get_productlines_count(db)
        response = ProductLineCountResponse.validate_with_logging({"table": "productlines", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/productlines/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
