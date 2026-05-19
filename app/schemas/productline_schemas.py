from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class ProductLineBase(LoggedBaseModel):
    productLine: str = Field(..., max_length=50)
    textDescription: Optional[str] = Field(None, max_length=4000)
    htmlDescription: Optional[str] = None


class ProductLineCreate(ProductLineBase):
    pass


class ProductLineOut(ProductLineBase):
    model_config = ConfigDict(from_attributes=True)


class ProductLineUpdate(LoggedBaseModel):
    textDescription: Optional[str] = Field(None, max_length=4000)
    htmlDescription: Optional[str] = None


class ProductLineCountResponse(LoggedBaseModel):
    table: str
    count: int
