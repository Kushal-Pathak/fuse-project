from pydantic import BaseModel


class CustomerCountResponse(BaseModel):
    table: str
    count: int


class TableCountResponse(BaseModel):
    table: str
    count: int


class AllTableCountsResponse(BaseModel):
    counts: list[TableCountResponse]
