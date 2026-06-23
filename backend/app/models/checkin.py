from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, Text, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Checkin(Base):
    __tablename__ = "checkins"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("checkin_tasks.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(3), server_default=func.now(3), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(3),
        server_default=func.now(3),
        onupdate=func.now(3),
        nullable=False,
    )
