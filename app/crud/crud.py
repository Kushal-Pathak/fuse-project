from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.database.database import SessionLocal

logger = get_logger(__name__)

TABLES = [
    "customers",
    "orders",
    "products",
    "employees",
    "offices",
    "payments",
    "orderdetails",
    "productlines",
]


def get_table_count(db: Session, table_name: str) -> int:
    logger.info(f"Fetching count from table '{table_name}'")

    try:
        result = db.execute(text(f'SELECT COUNT(*) FROM "{table_name}"'))
        count = int(result.scalar() or 0)
    except SQLAlchemyError as exc:
        logger.error(f"Failed to fetch count for table '{table_name}': {exc}")
        raise

    logger.info(f"Count for table '{table_name}' fetched successfully: {count}")
    return count


def get_customers_count(db: Session) -> int:
    return get_table_count(db, "customers")


def get_orders_count(db: Session) -> int:
    return get_table_count(db, "orders")


def get_products_count(db: Session) -> int:
    return get_table_count(db, "products")


def get_employees_count(db: Session) -> int:
    return get_table_count(db, "employees")


def get_offices_count(db: Session) -> int:
    return get_table_count(db, "offices")


def get_payments_count(db: Session) -> int:
    return get_table_count(db, "payments")


def get_orderdetails_count(db: Session) -> int:
    return get_table_count(db, "orderdetails")


def get_productlines_count(db: Session) -> int:
    return get_table_count(db, "productlines")


def get_all_tables_count(db: Session) -> list[dict[str, int | str]]:
    logger.info("Fetching counts for all tables in database")

    counts: list[dict[str, int | str]] = []

    for table_name in TABLES:
        try:
            count = get_table_count(db, table_name)
            counts.append(
                {
                    "table": table_name,
                    "count": count,
                }
            )
        except SQLAlchemyError as exc:
            logger.error(f"Failed to fetch count for table '{table_name}': {exc}")
            raise

    if not counts:
        logger.warning("No table counts were returned")

    return counts


def get_table_count_with_new_session(table_name: str) -> int:
    logger.info(f"Starting isolated count query for table '{table_name}'")
    db = SessionLocal()

    try:
        count = get_table_count(db, table_name)
        logger.info(f"Completed isolated count query for table '{table_name}'")
        return count
    except SQLAlchemyError as exc:
        logger.error(f"Isolated count query failed for table '{table_name}': {exc}")
        raise
    finally:
        db.close()
