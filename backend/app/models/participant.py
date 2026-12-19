from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Participant(Base):
    __tablename__ = "participants"

    __table_args__ = (
        UniqueConstraint(
            "receipt_id",
            "name",
            name="uq_participant_receipt_name",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id", ondelete="CASCADE"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)

    receipt = relationship(
        "Receipt",
        back_populates="participants",
    )

    shares = relationship(
        "ExpenseShare",
        back_populates="participant",
        cascade="all, delete-orphan",
    )