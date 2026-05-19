import asyncio
import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.crud.crud import (
    TABLES,
    get_all_tables_count,
    get_customers_count,
    get_employees_count,
    get_offices_count,
    get_orderdetails_count,
    get_orders_count,
    get_payments_count,
    get_productlines_count,
    get_products_count,
    get_table_count_with_new_session,
)
from app.schema.schemas import AllTableCountsResponse, CountResponse, OverallCountsResponse
from app.core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["Counts"]
)

COUNT_ENDPOINTS = {
    "customers": ("/customers/count", get_customers_count),
    "orders": ("/orders/count", get_orders_count),
    "products": ("/products/count", get_products_count),
    "employees": ("/employees/count", get_employees_count),
    "offices": ("/offices/count", get_offices_count),
    "payments": ("/payments/count", get_payments_count),
    "orderdetails": ("/orderdetails/count", get_orderdetails_count),
    "productlines": ("/productlines/count", get_productlines_count),
}


def _build_count_handler(table_name: str, endpoint: str, count_func):
    def _handler(db: Session = Depends(get_db)):
        logger.info(f"GET /api{endpoint} called")

        try:
            count = count_func(db)
            response = CountResponse.validate_with_logging(
                {
                    "table": table_name,
                    "count": count,
                }
            )
        except SQLAlchemyError:
            logger.error(f"GET /api{endpoint} failed due to database error")
            raise HTTPException(status_code=500, detail="Database operation failed")

        logger.info(f"GET /api{endpoint} completed successfully")
        return response

    return _handler


for table_name, (endpoint, count_func) in COUNT_ENDPOINTS.items():
    router.add_api_route(
        endpoint,
        _build_count_handler(table_name, endpoint, count_func),
        methods=["GET"],
        response_model=CountResponse,
    )


@router.get("/tables/count", response_model=AllTableCountsResponse)
def read_all_tables_count(db: Session = Depends(get_db)):
    logger.info("GET /api/tables/count called")

    try:
        counts = get_all_tables_count(db)
        response = AllTableCountsResponse.validate_with_logging(
            {
                "counts": counts
            }
        )
    except SQLAlchemyError:
        logger.error("GET /api/tables/count failed due to database error")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info("GET /api/tables/count completed successfully")
    return response


@router.get("/overall_counts", response_model=OverallCountsResponse)
async def read_overall_counts():
    logger.info("GET /api/overall_counts called")
    start_time = time.perf_counter()

    logger.info("Starting all 8 count tasks concurrently")
    tasks = [
        asyncio.to_thread(get_table_count_with_new_session, table_name)
        for table_name in TABLES
    ]

    try:
        results = await asyncio.gather(*tasks)
        logger.info("asyncio.gather() completed for /api/overall_counts")
    except Exception as exc:
        logger.error(f"GET /api/overall_counts failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    payload = {table_name: count for table_name, count in zip(TABLES, results)}

    response = OverallCountsResponse.validate_with_logging(payload)
    duration_ms = (time.perf_counter() - start_time) * 1000
    logger.info(f"GET /api/overall_counts completed successfully in {duration_ms:.2f}ms")

    return response
