from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.order_crud import (
    create_order,
    delete_order,
    get_order,
    get_order_orderdetails,
    get_orders_count,
    get_orders_list,
    update_order,
)
from app.database.database import get_db
from app.schemas.order_schemas import OrderCountResponse, OrderCreate, OrderOut, OrderUpdate
from app.schemas.orderdetail_schemas import OrderDetailOut

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Orders"])


@router.get("/orders", response_model=list[OrderOut])
def read_orders(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_orders_list(db, skip, limit)


@router.get("/orders/{orderNumber}", response_model=OrderOut)
def read_order(orderNumber: int, db: Session = Depends(get_db)):
    return get_order(db, orderNumber)


@router.get("/orders/{orderNumber}/orderdetails", response_model=list[OrderDetailOut])
def read_order_orderdetails(orderNumber: int, db: Session = Depends(get_db)):
    return get_order_orderdetails(db, orderNumber)


@router.post("/orders", response_model=OrderOut, status_code=201)
def create_order_record(data: OrderCreate, db: Session = Depends(get_db)):
    return create_order(db, data)


@router.put("/orders/{orderNumber}", response_model=OrderOut)
def update_order_record(orderNumber: int, data: OrderUpdate, db: Session = Depends(get_db)):
    return update_order(db, orderNumber, data)


@router.delete("/orders/{orderNumber}")
def delete_order_record(orderNumber: int, db: Session = Depends(get_db)):
    delete_order(db, orderNumber)
    return {"detail": f"Order '{orderNumber}' deleted successfully"}


@router.get("/orders/count", response_model=OrderCountResponse)
def read_orders_count(db: Session = Depends(get_db)):
    logger.info("GET /api/orders/count called")
    try:
        count = get_orders_count(db)
        response = OrderCountResponse.validate_with_logging({"table": "orders", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/orders/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
