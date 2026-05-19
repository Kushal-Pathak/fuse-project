from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.crud.product_crud import (
    create_product,
    delete_product,
    get_product,
    get_product_with_orderdetails,
    get_products_list,
    update_product,
)
from app.database.database import get_db
from app.schemas.product_schemas import (
    ProductCreate,
    ProductOut,
    ProductUpdate,
    ProductWithOrderDetailsOut,
)

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["Products Resource"])


@router.get("/products", response_model=list[ProductOut])
def read_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
    db: Session = Depends(get_db),
):
    logger.info(f"GET /api/products called with skip={skip}, limit={limit}")
    try:
        products = get_products_list(db, skip=skip, limit=limit)
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/products failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info(f"GET /api/products completed successfully with {len(products)} records")
    return products


@router.get("/products/{productCode}", response_model=ProductOut)
def read_product(productCode: str, db: Session = Depends(get_db)):
    logger.info(f"GET /api/products/{productCode} called")
    try:
        product = get_product(db, productCode)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/products/{productCode} failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info(f"GET /api/products/{productCode} completed successfully")
    return product


@router.get("/products/{productCode}/orderdetails", response_model=ProductWithOrderDetailsOut)
def read_product_with_orderdetails(productCode: str, db: Session = Depends(get_db)):
    logger.info(f"GET /api/products/{productCode}/orderdetails called")
    try:
        result = get_product_with_orderdetails(db, productCode)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error(f"GET /api/products/{productCode}/orderdetails failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    response = ProductWithOrderDetailsOut.validate_with_logging(
        {
            **ProductOut.model_validate(result["product"]).model_dump(),
            "orderdetails": [
                {
                    "orderNumber": item.orderNumber,
                    "productCode": item.productCode,
                    "quantityOrdered": item.quantityOrdered,
                    "priceEach": item.priceEach,
                    "orderLineNumber": item.orderLineNumber,
                }
                for item in result["orderdetails"]
            ],
        }
    )
    logger.info(f"GET /api/products/{productCode}/orderdetails completed successfully")
    return response


@router.post("/products", response_model=ProductOut, status_code=201)
def create_product_record(data: ProductCreate, db: Session = Depends(get_db)):
    logger.info(f"POST /api/products called for productCode={data.productCode}")
    try:
        created = create_product(db, data)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error(f"POST /api/products failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info(f"POST /api/products completed successfully for productCode={data.productCode}")
    return created


@router.put("/products/{productCode}", response_model=ProductOut)
def update_product_record(productCode: str, data: ProductUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT /api/products/{productCode} called")
    try:
        updated = update_product(db, productCode, data)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error(f"PUT /api/products/{productCode} failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info(f"PUT /api/products/{productCode} completed successfully")
    return updated


@router.delete("/products/{productCode}")
def delete_product_record(productCode: str, db: Session = Depends(get_db)):
    logger.info(f"DELETE /api/products/{productCode} called")
    try:
        delete_product(db, productCode)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error(f"DELETE /api/products/{productCode} failed: {exc}")
        raise HTTPException(status_code=500, detail="Database operation failed")

    logger.info(f"DELETE /api/products/{productCode} completed successfully")
    return {"detail": f"Product '{productCode}' deleted successfully"}
