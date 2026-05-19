from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logger import get_logger

logger = get_logger(__name__)


def get_count_by_table(db: Session, table_name: str) -> int:
    logger.info(f"Query start: count from table '{table_name}'")

    try:
        result = db.execute(text(f'SELECT COUNT(*) FROM "{table_name}"'))
        count = int(result.scalar() or 0)
    except SQLAlchemyError as exc:
        logger.error(f"Query failed for table '{table_name}': {exc}")
        raise

    logger.info(f"Query complete: table '{table_name}' count={count}")
    return count
