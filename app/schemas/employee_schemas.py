from typing import Optional

from pydantic import ConfigDict, Field

from app.schemas.base_schemas import LoggedBaseModel


class EmployeeBase(LoggedBaseModel):
    employeeNumber: int
    lastName: str = Field(..., max_length=50)
    firstName: str = Field(..., max_length=50)
    extension: str = Field(..., max_length=10)
    email: str = Field(..., max_length=100)
    officeCode: str = Field(..., max_length=10)
    reportsTo: Optional[int] = None
    jobTitle: str = Field(..., max_length=50)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeOut(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)


class EmployeeUpdate(LoggedBaseModel):
    lastName: Optional[str] = Field(None, max_length=50)
    firstName: Optional[str] = Field(None, max_length=50)
    extension: Optional[str] = Field(None, max_length=10)
    email: Optional[str] = Field(None, max_length=100)
    officeCode: Optional[str] = Field(None, max_length=10)
    reportsTo: Optional[int] = None
    jobTitle: Optional[str] = Field(None, max_length=50)


class EmployeeCountResponse(LoggedBaseModel):
    table: str
    count: int
