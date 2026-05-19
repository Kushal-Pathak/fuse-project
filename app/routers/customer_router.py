import asyncio
import time

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.customer_crud import (
    create_customer,
    delete_customer,
    get_customer,
    get_customer_orders,
    get_customer_payments,
    get_customers_count,
    get_customers_list,
    update_customer,
)
from app.crud.employee_crud import get_employees_count
from app.crud.office_crud import get_offices_count
from app.crud.order_crud import get_orders_count
from app.crud.orderdetail_crud import get_orderdetails_count
from app.crud.payment_crud import get_payments_count
from app.crud.product_crud import get_products_count
from app.crud.productline_crud import get_productlines_count
from app.database.database import SessionLocal, get_db
from app.schemas.base_schemas import LoggedBaseModel
from app.schemas.customer_schemas import (
    CustomerCountResponse,
    CustomerCreate,
    CustomerOut,
    CustomerUpdate,
)
from app.schemas.order_schemas import OrderOut
from app.schemas.payment_schemas import PaymentOut

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Customers"])


class OverallCountsResponse(LoggedBaseModel):
    customers: int
    orders: int
    products: int
    employees: int
    offices: int
    payments: int
    orderdetails: int
    productlines: int


@router.get("/customers", response_model=list[CustomerOut])
def read_customers(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1), db: Session = Depends(get_db)):
    return get_customers_list(db, skip, limit)


@router.get("/customers/{customerNumber}", response_model=CustomerOut)
def read_customer(customerNumber: int, db: Session = Depends(get_db)):
    return get_customer(db, customerNumber)


@router.get("/customers/{customerNumber}/orders", response_model=list[OrderOut])
def read_customer_orders(customerNumber: int, db: Session = Depends(get_db)):
    return get_customer_orders(db, customerNumber)


@router.get("/customers/{customerNumber}/payments", response_model=list[PaymentOut])
def read_customer_payments(customerNumber: int, db: Session = Depends(get_db)):
    return get_customer_payments(db, customerNumber)


@router.post("/customers", response_model=CustomerOut, status_code=201)
def create_customer_record(data: CustomerCreate, db: Session = Depends(get_db)):
    return create_customer(db, data)


@router.put("/customers/{customerNumber}", response_model=CustomerOut)
def update_customer_record(customerNumber: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    return update_customer(db, customerNumber, data)


@router.delete("/customers/{customerNumber}")
def delete_customer_record(customerNumber: int, db: Session = Depends(get_db)):
    delete_customer(db, customerNumber)
    return {"detail": f"Customer '{customerNumber}' deleted successfully"}


@router.get("/customers/count", response_model=CustomerCountResponse)
def read_customers_count(db: Session = Depends(get_db)):
    logger.info("GET /api/customers/count called")
    try:
        count = get_customers_count(db)
        response = CustomerCountResponse.validate_with_logging({"table": "customers", "count": count})
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/customers/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")
    return response


def _count_with_isolated_session(count_func) -> int:
    db = SessionLocal()
    try:
        return count_func(db)
    finally:
        db.close()


@router.get("/overall_counts", response_model=OverallCountsResponse)
async def read_overall_counts():
    logger.info("GET /api/overall_counts called")
    start_time = time.perf_counter()

    tasks = [
        asyncio.to_thread(_count_with_isolated_session, get_customers_count),
        asyncio.to_thread(_count_with_isolated_session, get_orders_count),
        asyncio.to_thread(_count_with_isolated_session, get_products_count),
        asyncio.to_thread(_count_with_isolated_session, get_employees_count),
        asyncio.to_thread(_count_with_isolated_session, get_offices_count),
        asyncio.to_thread(_count_with_isolated_session, get_payments_count),
        asyncio.to_thread(_count_with_isolated_session, get_orderdetails_count),
        asyncio.to_thread(_count_with_isolated_session, get_productlines_count),
    ]

    try:
        (
            customers,
            orders,
            products,
            employees,
            offices,
            payments,
            orderdetails,
            productlines,
        ) = await asyncio.gather(*tasks)
    except Exception as exc:
        logger.error(f"GET /api/overall_counts failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    response = OverallCountsResponse.validate_with_logging(
        {
            "customers": customers,
            "orders": orders,
            "products": products,
            "employees": employees,
            "offices": offices,
            "payments": payments,
            "orderdetails": orderdetails,
            "productlines": productlines,
        }
    )
    duration_ms = (time.perf_counter() - start_time) * 1000
    logger.info(f"GET /api/overall_counts completed successfully in {duration_ms:.2f}ms")
    return response
