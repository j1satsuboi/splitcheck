
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ShareInput(BaseModel):
    participant_id: int = Field(gt=0)
    amount_kopecks: int = Field(gt=0)


class ShareDistribution(BaseModel):
    mode: Literal["equal", "custom"]
    participant_ids: list[int] = Field(min_length=1)
    shares: list[ShareInput] = []

    @model_validator(mode="after")
    def validate_distribution(self):
        if len(set(self.participant_ids)) != len(self.participant_ids):
            raise ValueError("Участники не должны повторяться")

        if self.mode == "custom":
            if self.shares:
                share_ids = [share.participant_id for share in self.shares]

                if len(set(share_ids)) != len(share_ids):
                    raise ValueError("Доли участников не должны повторяться")

                if set(share_ids) != set(self.participant_ids):
                    raise ValueError("Доли должны быть указаны для всех участников")

        return self


class TransferResponse(BaseModel):
    from_participant_id: int
    from_name: str
    to_participant_id: int
    to_name: str
    amount_kopecks: int


class ParticipantBalance(BaseModel):
    participant_id: int
    name: str
    paid_kopecks: int
    share_kopecks: int
    balance_kopecks: int


class CalculationResponse(BaseModel):
    total_kopecks: int
    balances: list[ParticipantBalance]
    transfers: list[TransferResponse]
