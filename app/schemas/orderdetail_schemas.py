from decimal import Decimal
from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class OrderDetailBase(LoggedBaseModel):
    orderNumber: int
    productCode: str = Field(..., max_length=15)
    quantityOrdered: int = Field(..., ge=1)
    priceEach: Decimal = Field(..., decimal_places=2, max_digits=10)
    orderLineNumber: int = Field(..., ge=1)


class OrderDetailCreate(OrderDetailBase):
    pass


class OrderDetailOut(OrderDetailBase):
    model_config = ConfigDict(from_attributes=True)


class OrderDetailUpdate(LoggedBaseModel):
    quantityOrdered: Optional[int] = Field(None, ge=1)
    priceEach: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)
    orderLineNumber: Optional[int] = Field(None, ge=1)


class OrderDetailCountResponse(LoggedBaseModel):
    table: str
    count: int
