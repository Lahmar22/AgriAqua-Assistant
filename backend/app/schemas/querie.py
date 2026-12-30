from datetime import datetime
from pydantic import BaseModel, ConfigDict


class QueryCreate(BaseModel):

    question: str


class QueryResponse(BaseModel):

    id: int
    question: str
    answer: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )