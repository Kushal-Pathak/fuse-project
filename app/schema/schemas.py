from pydantic import BaseModel


class CustomerCountResponse(BaseModel):
    table: str
    count: int