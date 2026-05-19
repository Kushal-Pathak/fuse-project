from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.orderdetail_crud import (
    create_orderdetail,
    delete_orderdetail,
    get_orderdetail,
    get_orderdetails_count,
    get_orderdetails_list,
    update_orderdetail,
)
from app.database.database import get_db
from app.schemas.orderdetail_schemas import (
    OrderDetailCountResponse,
    OrderDetailCreate,
    OrderDetailOut,
    OrderDetailUpdate,
)

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["OrderDetails"])


@router.get("/orderdetails", response_model=list[OrderDetailOut])
def read_orderdetails(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_orderdetails_list(db, skip, limit)


@router.get("/orderdetails/{orderNumber}/{productCode}", response_model=OrderDetailOut)
def read_orderdetail(orderNumber: int, productCode: str, db: Session = Depends(get_db)):
    return get_orderdetail(db, orderNumber, productCode)


@router.post("/orderdetails", response_model=OrderDetailOut, status_code=201)
def create_orderdetail_record(data: OrderDetailCreate, db: Session = Depends(get_db)):
    return create_orderdetail(db, data)


@router.put("/orderdetails/{orderNumber}/{productCode}", response_model=OrderDetailOut)
def update_orderdetail_record(orderNumber: int, productCode: str, data: OrderDetailUpdate, db: Session = Depends(get_db)):
    return update_orderdetail(db, orderNumber, productCode, data)


@router.delete("/orderdetails/{orderNumber}/{productCode}")
def delete_orderdetail_record(orderNumber: int, productCode: str, db: Session = Depends(get_db)):
    delete_orderdetail(db, orderNumber, productCode)
    return {"detail": f"OrderDetail '{orderNumber}/{productCode}' deleted successfully"}


@router.get("/orderdetails/count", response_model=OrderDetailCountResponse)
def read_orderdetails_count(db: Session = Depends(get_db)):
    logger.info("GET /api/orderdetails/count called")
    try:
        count = get_orderdetails_count(db)
        response = OrderDetailCountResponse.validate_with_logging({"table": "orderdetails", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/orderdetails/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
