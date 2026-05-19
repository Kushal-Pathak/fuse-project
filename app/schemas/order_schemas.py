from datetime import date
from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class OrderBase(LoggedBaseModel):
    orderNumber: int
    orderDate: date
    requiredDate: date
    shippedDate: Optional[date] = None
    status: str = Field(..., max_length=15)
    comments: Optional[str] = None
    customerNumber: int


class OrderCreate(OrderBase):
    pass


class OrderOut(OrderBase):
    model_config = ConfigDict(from_attributes=True)


class OrderUpdate(LoggedBaseModel):
    orderDate: Optional[date] = None
    requiredDate: Optional[date] = None
    shippedDate: Optional[date] = None
    status: Optional[str] = Field(None, max_length=15)
    comments: Optional[str] = None
    customerNumber: Optional[int] = None


class OrderCountResponse(LoggedBaseModel):
    table: str
    count: int
