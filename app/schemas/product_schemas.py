from decimal import Decimal
from typing import Optional

from pydantic import ConfigDict, Field, model_validator

from app.schemas.base_schemas import LoggedBaseModel


class ProductBase(LoggedBaseModel):
    productCode: str = Field(..., max_length=15)
    productName: str = Field(..., max_length=70)
    productLine: str = Field(..., max_length=50)
    productScale: str = Field(..., max_length=10)
    productVendor: str = Field(..., max_length=50)
    productDescription: str
    quantityInStock: int = Field(..., ge=0)
    buyPrice: Decimal = Field(..., decimal_places=2, max_digits=10)
    MSRP: Decimal = Field(..., decimal_places=2, max_digits=10)

    @model_validator(mode="after")
    def validate_prices(self):
        if self.MSRP < self.buyPrice:
            raise ValueError("MSRP must be greater than or equal to buyPrice")
        return self


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)


class ProductUpdate(LoggedBaseModel):
    productName: Optional[str] = Field(None, max_length=70)
    productLine: Optional[str] = Field(None, max_length=50)
    productScale: Optional[str] = Field(None, max_length=10)
    productVendor: Optional[str] = Field(None, max_length=50)
    productDescription: Optional[str] = None
    quantityInStock: Optional[int] = Field(None, ge=0)
    buyPrice: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)
    MSRP: Optional[Decimal] = Field(None, decimal_places=2, max_digits=10)


class OrderDetailOut(LoggedBaseModel):
    orderNumber: int
    productCode: str
    quantityOrdered: int
    priceEach: Decimal
    orderLineNumber: int

    model_config = ConfigDict(from_attributes=True)


class ProductWithOrderDetailsOut(ProductOut):
    orderdetails: list[OrderDetailOut] = []


class ProductCountResponse(LoggedBaseModel):
    table: str
    count: int
