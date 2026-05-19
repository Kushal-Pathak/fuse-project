from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.payment_crud import (
    create_payment,
    delete_payment,
    get_payment,
    get_payments_count,
    get_payments_list,
    update_payment,
)
from app.database.database import get_db
from app.schemas.payment_schemas import PaymentCountResponse, PaymentCreate, PaymentOut, PaymentUpdate

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Payments"])


@router.get("/payments", response_model=list[PaymentOut])
def read_payments(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_payments_list(db, skip, limit)


@router.get("/payments/{customerNumber}/{checkNumber}", response_model=PaymentOut)
def read_payment(customerNumber: int, checkNumber: str, db: Session = Depends(get_db)):
    return get_payment(db, customerNumber, checkNumber)


@router.post("/payments", response_model=PaymentOut, status_code=201)
def create_payment_record(data: PaymentCreate, db: Session = Depends(get_db)):
    return create_payment(db, data)


@router.put("/payments/{customerNumber}/{checkNumber}", response_model=PaymentOut)
def update_payment_record(customerNumber: int, checkNumber: str, data: PaymentUpdate, db: Session = Depends(get_db)):
    return update_payment(db, customerNumber, checkNumber, data)


@router.delete("/payments/{customerNumber}/{checkNumber}")
def delete_payment_record(customerNumber: int, checkNumber: str, db: Session = Depends(get_db)):
    delete_payment(db, customerNumber, checkNumber)
    return {"detail": f"Payment '{customerNumber}/{checkNumber}' deleted successfully"}


@router.get("/payments/count", response_model=PaymentCountResponse)
def read_payments_count(db: Session = Depends(get_db)):
    logger.info("GET /api/payments/count called")
    try:
        count = get_payments_count(db)
        response = PaymentCountResponse.validate_with_logging({"table": "payments", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/payments/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response
