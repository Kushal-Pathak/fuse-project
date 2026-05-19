from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class OfficeBase(LoggedBaseModel):
    officeCode: str = Field(..., max_length=10)
    city: str = Field(..., max_length=50)
    phone: str = Field(..., max_length=50)
    addressLine1: str = Field(..., max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    country: str = Field(..., max_length=50)
    postalCode: str = Field(..., max_length=15)
    territory: str = Field(..., max_length=10)


class OfficeCreate(OfficeBase):
    pass


class OfficeOut(OfficeBase):
    model_config = ConfigDict(from_attributes=True)


class OfficeUpdate(LoggedBaseModel):
    city: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=50)
    addressLine1: Optional[str] = Field(None, max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=50)
    postalCode: Optional[str] = Field(None, max_length=15)
    territory: Optional[str] = Field(None, max_length=10)


class OfficeCountResponse(LoggedBaseModel):
    table: str
    count: int
