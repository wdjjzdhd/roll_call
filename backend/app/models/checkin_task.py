from datetime import datetime
from sqlalchemy import BigInteger, String, DateTime, func, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CheckinTask(Base):
    __tablename__ = "checkin_tasks"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    class_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("classes.id"), nullable=False
    )
    creator_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    checkin_type: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False, default="")
    start_at: Mapped[datetime] = mapped_column(DateTime(3), nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime(3), nullable=False)
    is_required: Mapped[bool] = mapped_column(default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="published")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(3), server_default=func.now(3), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(3),
        server_default=func.now(3),
        onupdate=func.now(3),
        nullable=False,
    )
