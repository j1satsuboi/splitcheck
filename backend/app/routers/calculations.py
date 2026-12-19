
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Expense, ExpenseShare, Participant, Receipt
from app.schemas.calculation import (
    CalculationResponse,
    ParticipantBalance,
    TransferResponse,
)
from app.services.calculation import calculate_transfers

router = APIRouter(
    prefix="/api/receipts",
    tags=["Расчёты"],
)


@router.get(
    "/{receipt_id}/calculate",
    response_model=CalculationResponse,
)
def calculate_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(status_code=404, detail="Чек не найден")

    participants = db.scalars(
        select(Participant).where(
            Participant.receipt_id == receipt_id
        )
    ).all()

    expenses = db.scalars(
        select(Expense).where(
            Expense.receipt_id == receipt_id
        )
    ).all()

    if not participants:
        raise HTTPException(
            status_code=400,
            detail="В чеке нет участников",
        )

    if not expenses:
        raise HTTPException(
            status_code=400,
            detail="В чеке нет покупок",
        )

    participant_ids = {participant.id for participant in participants}

    paid = {participant.id: 0 for participant in participants}
    shares = {participant.id: 0 for participant in participants}
    total = 0

    for expense in expenses:
        total += expense.amount_kopecks
        paid[expense.paid_by_participant_id] += expense.amount_kopecks

        expense_shares = db.scalars(
            select(ExpenseShare).where(
                ExpenseShare.expense_id == expense.id
            )
        ).all()

        if not expense_shares:
            raise HTTPException(
                status_code=400,
                detail=f"Не распределена стоимость покупки: {expense.name}",
            )

        allocated = 0

        for share in expense_shares:
            if share.participant_id not in participant_ids:
                raise HTTPException(
                    status_code=400,
                    detail="Обнаружена некорректная доля участника",
                )

            allocated += share.amount_kopecks
            shares[share.participant_id] += share.amount_kopecks

        if allocated != expense.amount_kopecks:
            raise HTTPException(
                status_code=400,
                detail=f"Доли покупки «{expense.name}» распределены некорректно",
            )

    balances = {
        participant.id: paid[participant.id] - shares[participant.id]
        for participant in participants
    }

    if sum(balances.values()) != 0:
        raise HTTPException(
            status_code=400,
            detail="Баланс чека не сходится",
        )

    transfers = calculate_transfers(balances)

    names = {
        participant.id: participant.name
        for participant in participants
    }

    return CalculationResponse(
        total_kopecks=total,
        balances=[
            ParticipantBalance(
                participant_id=participant.id,
                name=participant.name,
                paid_kopecks=paid[participant.id],
                share_kopecks=shares[participant.id],
                balance_kopecks=balances[participant.id],
            )
            for participant in participants
        ],
        transfers=[
            TransferResponse(
                from_participant_id=transfer["from_participant_id"],
                from_name=names[transfer["from_participant_id"]],
                to_participant_id=transfer["to_participant_id"],
                to_name=names[transfer["to_participant_id"]],
                amount_kopecks=transfer["amount_kopecks"],
            )
            for transfer in transfers
        ],
    )
