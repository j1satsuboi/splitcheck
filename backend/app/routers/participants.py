
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Participant, Receipt
from app.schemas.receipt import ParticipantCreate, ParticipantResponse

router = APIRouter(
    prefix="/api/receipts/{receipt_id}/participants",
    tags=["Участники"],
)


@router.post(
    "",
    response_model=ParticipantResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_participant(
    receipt_id: int,
    data: ParticipantCreate,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=404,
            detail="Чек не найден",
        )

    name = data.name.strip()

    if not name:
        raise HTTPException(
            status_code=422,
            detail="Имя участника не может быть пустым",
        )

    participant = Participant(
        receipt_id=receipt_id,
        name=name,
    )

    db.add(participant)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Участник с таким именем уже существует в этом чеке",
        )

    db.refresh(participant)
    return participant


@router.get("", response_model=list[ParticipantResponse])
def get_participants(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(status_code=404, detail="Чек не найден")

    statement = select(Participant).where(
        Participant.receipt_id == receipt_id
    )

    return db.scalars(statement).all()
