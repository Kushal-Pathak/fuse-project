from pydantic import BaseModel, ValidationError

from app.core.logger import get_logger

logger = get_logger(__name__)


class LoggedBaseModel(BaseModel):
    @classmethod
    def validate_with_logging(cls, data: dict):
        try:
            return cls.model_validate(data)
        except ValidationError as exc:
            logger.error(f"Validation error in {cls.__name__}: {exc}")
            raise


class CountResponse(LoggedBaseModel):
    table: str
    count: int


class TableCountResponse(LoggedBaseModel):
    table: str
    count: int


class AllTableCountsResponse(LoggedBaseModel):
    counts: list[TableCountResponse]


class OverallCountsResponse(LoggedBaseModel):
    customers: int
    orders: int
    products: int
    employees: int
    offices: int
    payments: int
    orderdetails: int
    productlines: int
