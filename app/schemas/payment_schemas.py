from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class PaymentBase(LoggedBaseModel):
    customerNumber: int
    checkNumber: str = Field(..., max_length=50)
    paymentDate: date
    amount: Decimal = Field(..., decimal_places=2, max_digits=10)


class PaymentCreate(PaymentBase):
    pass


class PaymentOut(PaymentBase):
    model_config = ConfigDict(from_attributes=True)


class PaymentUpdate(LoggedBaseModel):
    paymentDate: Optional[date] = None
    amount: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)


class PaymentCountResponse(LoggedBaseModel):
    table: str
    count: int
