from sqlalchemy import CheckConstraint, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ExpenseShare(Base):
    __tablename__ = "expense_shares"

    __table_args__ = (
        CheckConstraint(
            "amount_kopecks >= 0",
            name="check_share_amount_nonnegative",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    expense_id: Mapped[int] = mapped_column(
        ForeignKey("expenses.id", ondelete="CASCADE"),
        nullable=False,
    )

    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"),
        nullable=False,
    )

    amount_kopecks: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    expense = relationship(
        "Expense",
        back_populates="shares",
    )

    participant = relationship(
        "Participant",
        back_populates="shares",
    )