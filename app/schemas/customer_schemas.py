from decimal import Decimal
from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class CustomerBase(LoggedBaseModel):
    customerName: str = Field(..., max_length=50)
    contactLastName: str = Field(..., max_length=50)
    contactFirstName: str = Field(..., max_length=50)
    phone: str = Field(..., max_length=50)
    addressLine1: str = Field(..., max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    city: str = Field(..., max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    postalCode: Optional[str] = Field(None, max_length=15)
    country: str = Field(..., max_length=50)
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)


class CustomerCreate(CustomerBase):
    customerNumber: int


class CustomerOut(CustomerBase):
    customerNumber: int

    model_config = ConfigDict(from_attributes=True)


class CustomerUpdate(LoggedBaseModel):
    customerName: Optional[str] = Field(None, max_length=50)
    contactLastName: Optional[str] = Field(None, max_length=50)
    contactFirstName: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=50)
    addressLine1: Optional[str] = Field(None, max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    postalCode: Optional[str] = Field(None, max_length=15)
    country: Optional[str] = Field(None, max_length=50)
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)


class CustomerCountResponse(LoggedBaseModel):
    table: str
    count: int
