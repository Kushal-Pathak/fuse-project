from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.product_crud import get_products_count
from app.database.database import get_db
from app.schemas.product_schemas import ProductCountResponse

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["Products"])


@router.get("/products/count", response_model=ProductCountResponse)
def read_products_count(db: Session = Depends(get_db)):
    logger.info("GET /api/products/count called")

    try:
        count = get_products_count(db)
        response = ProductCountResponse.validate_with_logging(
            {
                "table": "products",
                "count": count,
            }
        )
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/products/count failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info("GET /api/products/count completed successfully")
    return response
