from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.crud.crud import get_customers_count
from app.schema.schemas import CustomerCountResponse
from app.core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["Customers"]
)


@router.get("/customers/count", response_model=CustomerCountResponse)
def read_customers_count(db: Session = Depends(get_db)):
    logger.info("GET /api/customers/count called")

    count = get_customers_count(db)

    return {
        "table": "customers",
        "count": count
    }