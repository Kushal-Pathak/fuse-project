from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.crud.common_crud import get_count_by_table
from app.core.logger import get_logger
from app.schema.models import OrderDetail, Product, ProductLine
from app.schemas.product_schemas import ProductCreate, ProductUpdate

logger = get_logger(__name__)


def get_products_count(db: Session) -> int:
    return get_count_by_table(db, "products")


def get_products_list(db: Session, skip: int = 0, limit: int = 100) -> list[Product]:
    logger.info(f"Listing products with pagination skip={skip}, limit={limit}")
    products = db.query(Product).offset(skip).limit(limit).all()
    logger.info(f"Listed {len(products)} products")
    return products


def get_product(db: Session, id: str) -> Product:
    logger.info(f"Fetching product by productCode={id}")
    product = db.query(Product).filter(Product.productCode == id).first()
    if not product:
        logger.warning(f"Product not found for productCode={id}")
        raise HTTPException(status_code=404, detail=f"Product '{id}' not found")
    logger.info(f"Fetched product productCode={id}")
    return product


def create_product(db: Session, data: ProductCreate) -> Product:
    logger.info(f"Creating product productCode={data.productCode}")

    product_line_exists = (
        db.query(ProductLine)
        .filter(ProductLine.productLine == data.productLine)
        .first()
    )
    if not product_line_exists:
        logger.error(f"Invalid productLine FK during create: {data.productLine}")
        raise HTTPException(
            status_code=422,
            detail=f"Invalid productLine '{data.productLine}'. It does not exist.",
        )

    product = Product(**data.model_dump())
    db.add(product)

    try:
        db.commit()
        db.refresh(product)
    except IntegrityError as exc:
        db.rollback()
        logger.error(f"Integrity error while creating product {data.productCode}: {exc}")
        raise HTTPException(status_code=422, detail="Could not create product due to invalid data")
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(f"Database error while creating product {data.productCode}: {exc}")
        raise

    logger.info(f"Created product productCode={data.productCode}")
    return product


def update_product(db: Session, id: str, data: ProductUpdate) -> Product:
    logger.info(f"Updating product productCode={id}")
    product = get_product(db, id)
    update_data = data.model_dump(exclude_unset=True)

    if "productLine" in update_data:
        product_line_exists = (
            db.query(ProductLine)
            .filter(ProductLine.productLine == update_data["productLine"])
            .first()
        )
        if not product_line_exists:
            logger.error(f"Invalid productLine FK during update: {update_data['productLine']}")
            raise HTTPException(
                status_code=422,
                detail=f"Invalid productLine '{update_data['productLine']}'. It does not exist.",
            )

    final_buy_price = update_data.get("buyPrice", product.buyPrice)
    final_msrp = update_data.get("MSRP", product.MSRP)
    if final_msrp < final_buy_price:
        logger.error(f"Invalid pricing during update for productCode={id}")
        raise HTTPException(
            status_code=422,
            detail="MSRP must be greater than or equal to buyPrice",
        )

    for field, value in update_data.items():
        setattr(product, field, value)

    try:
        db.commit()
        db.refresh(product)
    except IntegrityError as exc:
        db.rollback()
        logger.error(f"Integrity error while updating product {id}: {exc}")
        raise HTTPException(status_code=422, detail="Could not update product due to invalid data")
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(f"Database error while updating product {id}: {exc}")
        raise

    logger.info(f"Updated product productCode={id}")
    return product


def delete_product(db: Session, id: str) -> Product:
    logger.info(f"Deleting product productCode={id}")
    product = get_product(db, id)

    try:
        db.delete(product)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(f"Database error while deleting product {id}: {exc}")
        raise

    logger.info(f"Deleted product productCode={id}")
    return product


def get_product_with_orderdetails(db: Session, id: str) -> dict:
    logger.info(f"Fetching product with orderdetails productCode={id}")
    product = get_product(db, id)
    orderdetails = db.query(OrderDetail).filter(OrderDetail.productCode == id).all()
    logger.info(
        f"Fetched productCode={id} with {len(orderdetails)} orderdetail rows"
    )
    return {
        "product": product,
        "orderdetails": orderdetails,
    }
