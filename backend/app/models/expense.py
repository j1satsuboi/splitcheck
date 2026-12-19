
from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    __table_args__ = (
        CheckConstraint(
            "amount_kopecks > 0",
            name="check_expense_amount_positive",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id", ondelete="CASCADE"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)

    amount_kopecks: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    paid_by_participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id"),
        nullable=False,
    )

    receipt = relationship(
        "Receipt",
        back_populates="expenses",
    )

    paid_by = relationship(
        "Participant",
        foreign_keys=[paid_by_participant_id],
    )

    shares = relationship(
        "ExpenseShare",
        back_populates="expense",
        cascade="all, delete-orphan",
    )
