
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Expense, Receipt
from app.schemas.receipt import ExpenseCreate, ExpenseResponse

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

    expense = Expense(
        receipt_id=receipt_id,
        name=data.name.strip(),
        amount_kopecks=data.amount_kopecks,
    )

    if not expense.name:
        raise HTTPException(
            status_code=422,
            detail="Название покупки не может быть пустым",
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
        raise HTTPException(status_code=404, detail="Чек не найден")

    statement = select(Expense).where(
        Expense.receipt_id == receipt_id
    )

    return db.scalars(statement).all()
