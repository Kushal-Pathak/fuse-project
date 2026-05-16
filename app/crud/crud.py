from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.logger import get_logger

logger = get_logger(__name__)

TABLES = [
    "productlines",
    "products",
    "offices",
    "employees",
    "customers",
    "payments",
    "orders",
    "orderdetails",
]


def get_customers_count(db: Session) -> int:
    logger.info("Fetching customers count from database")

    result = db.execute(text("SELECT COUNT(*) FROM customers"))
    count = result.scalar()

    return count


def get_all_tables_count(db: Session) -> list[dict[str, int | str]]:
    logger.info("Fetching counts for all tables in database")

    counts: list[dict[str, int | str]] = []

    for table_name in TABLES:
        result = db.execute(text(f'SELECT COUNT(*) FROM "{table_name}"'))
        count = result.scalar()
        counts.append(
            {
                "table": table_name,
                "count": int(count or 0),
            }
        )

    return counts
