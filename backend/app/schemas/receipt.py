
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReceiptCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)


class ReceiptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    created_at: datetime


class ParticipantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class ParticipantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    receipt_id: int
    name: str


class ExpenseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    amount_kopecks: int = Field(gt=0)
    paid_by_participant_id: int = Field(gt=0)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    receipt_id: int
    name: str
    amount_kopecks: int
    paid_by_participant_id: int
