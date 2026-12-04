import uuid
from datetime import datetime
from sqlalchemy import DateTime, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from ...core.database import Base

class Book(Base):
    """ORM модель для библиотечного каталога"""

    __tablename__ = "books"

    book_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500), index=True)
    author: Mapped[str] = mapped_column(String(300), index=True)
    year: Mapped[int] = mapped_column(index=True)
    genre: Mapped[str] = mapped_column(String(100), index=True)
    pages: Mapped[int]
    available: Mapped[bool] = mapped_column(default=True, index=True)

    isbn: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    extra: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 server_default=func.now(),
                                                 onupdate=func.now(),
                                                )
