
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Receipt
from app.schemas.receipt import ReceiptCreate, ReceiptResponse

router = APIRouter(
    prefix="/api/receipts",
    tags=["Чеки"],
)


@router.post(
    "",
    response_model=ReceiptResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_receipt(
    data: ReceiptCreate,
    db: Session = Depends(get_db),
):
    receipt = Receipt(title=data.title.strip())

    if not receipt.title:
        raise HTTPException(
            status_code=422,
            detail="Название чека не может быть пустым",
        )

    db.add(receipt)
    db.commit()
    db.refresh(receipt)

    return receipt


@router.get("", response_model=list[ReceiptResponse])
def get_receipts(db: Session = Depends(get_db)):
    statement = select(Receipt).order_by(Receipt.created_at.desc())
    return db.scalars(statement).all()


@router.get("/{receipt_id}", response_model=ReceiptResponse)
def get_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=404,
            detail="Чек не найден",
        )

    return receipt


@router.delete(
    "/{receipt_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = db.get(Receipt, receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=404,
            detail="Чек не найден",
        )

    db.delete(receipt)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
