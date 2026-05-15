from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.logger import get_logger

logger = get_logger(__name__)


def get_customers_count(db: Session) -> int:
    logger.info("Fetching customers count from database")

    result = db.execute(text("SELECT COUNT(*) FROM customers"))
    count = result.scalar()

    return count