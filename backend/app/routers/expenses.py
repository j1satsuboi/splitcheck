
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Expense, ExpenseShare, Participant, Receipt
from app.schemas.receipt import ExpenseCreate, ExpenseResponse
from app.schemas.calculation import ShareDistribution
from app.services.calculation import split_equally

from app.models import Expense, Receipt, Participant, ExpenseShare
from app.schemas.calculation import ShareDistribution
from app.services.calculation import split_equally
from sqlalchemy import select


router = APIRouter(
    prefix="/api/receipts/{receipt_id}/expenses",
    tags=["Покупки"],
)


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_expense(
    receipt_id: int,
    data: ExpenseCreate,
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
            detail="Название покупки не может быть пустым",
        )

    payer = db.get(Participant, data.paid_by_participant_id)

    if payer is None or payer.receipt_id != receipt_id:
        raise HTTPException(
            status_code=400,
            detail="Плательщик не является участником этого чека",
        )

    expense = Expense(
        receipt_id=receipt_id,
        name=name,
        amount_kopecks=data.amount_kopecks,
        paid_by_participant_id=data.paid_by_participant_id,
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense


@router.get("", response_model=list[ExpenseResponse])
def get_expenses(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=404,
            detail="Чек не найден",
        )

    statement = select(Expense).where(
        Expense.receipt_id == receipt_id
    )

    return db.scalars(statement).all()


@router.put("/{expense_id}/shares")
def distribute_expense(
    receipt_id: int,
    expense_id: int,
    data: ShareDistribution,
    db: Session = Depends(get_db),
):
    expense = db.get(Expense, expense_id)

    if expense is None or expense.receipt_id != receipt_id:
        raise HTTPException(
            status_code=404,
            detail="Покупка не найдена",
        )

    participants = db.scalars(
        select(Participant).where(
            Participant.receipt_id == receipt_id,
            Participant.id.in_(data.participant_ids),
        )
    ).all()

    if len(participants) != len(data.participant_ids):
        raise HTTPException(
            status_code=400,
            detail="Один или несколько участников не найдены",
        )

    if data.mode == "equal":
        distribution = split_equally(
            expense.amount_kopecks,
            data.participant_ids,
        )
    else:
        distribution = {
            share.participant_id: share.amount_kopecks
            for share in data.shares
        }

        if sum(distribution.values()) != expense.amount_kopecks:
            raise HTTPException(
                status_code=400,
                detail="Сумма долей должна совпадать со стоимостью покупки",
            )

    db.query(ExpenseShare).filter(
        ExpenseShare.expense_id == expense_id
    ).delete()

    for participant_id, amount in distribution.items():
        db.add(
            ExpenseShare(
                expense_id=expense_id,
                participant_id=participant_id,
                amount_kopecks=amount,
            )
        )

    db.commit()

    return {
        "message": "Доли успешно распределены",
        "shares": [
            {
                "participant_id": participant_id,
                "amount_kopecks": amount,
            }
            for participant_id, amount in distribution.items()
        ],
    }


@router.put("/{expense_id}/shares")
def distribute_expense(
    receipt_id: int,
    expense_id: int,
    data: ShareDistribution,
    db: Session = Depends(get_db),
):
    expense = db.get(Expense, expense_id)

    if expense is None or expense.receipt_id != receipt_id:
        raise HTTPException(status_code=404, detail="Покупка не найдена")

    participants = db.scalars(
        select(Participant).where(
            Participant.receipt_id == receipt_id,
            Participant.id.in_(data.participant_ids),
        )
    ).all()

    if len(participants) != len(data.participant_ids):
        raise HTTPException(
            status_code=400,
            detail="Один или несколько участников не найдены",
        )

    if data.mode == "equal":
        distribution = split_equally(
            expense.amount_kopecks,
            data.participant_ids,
        )
    else:
        distribution = {
            share.participant_id: share.amount_kopecks
            for share in data.shares
        }

        if sum(distribution.values()) != expense.amount_kopecks:
            raise HTTPException(
                status_code=400,
                detail="Сумма долей должна совпадать со стоимостью покупки",
            )

    db.query(ExpenseShare).filter(
        ExpenseShare.expense_id == expense_id
    ).delete()

    for participant_id, amount in distribution.items():
        db.add(
            ExpenseShare(
                expense_id=expense_id,
                participant_id=participant_id,
                amount_kopecks=amount,
            )
        )

    db.commit()

    return {
        "message": "Доли успешно распределены",
        "shares": [
            {
                "participant_id": participant_id,
                "amount_kopecks": amount,
            }
            for participant_id, amount in distribution.items()
        ],
    }
