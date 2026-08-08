"""Модуль SQLAlchemy-модели для хранения результатов поиска и кэширования egrul_nalog."""

from sqlalchemy import Boolean, Index, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base


class EgrulCompanyCache(Base):
    """Единая таблица для хранения результатов поиска как по ИНН, так и по названию компании."""

    __tablename__ = "egrul_company_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[str] = mapped_column(
        String(36), nullable=False, doc="Индекс связи с задачами оркестратора"
    )
    input_type: Mapped[str] = mapped_column(
        String(50), nullable=False, doc="Тип входных данных (inn / company_name)"
    )
    query_value: Mapped[str] = mapped_column(
        String(255), nullable=False, doc="Входящее значение запроса"
    )
    data: Mapped[dict] = mapped_column(
        JSON, nullable=False, doc="Структурированный JSON-ответ результата"
    )
    from_cache: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Индексы строго по спецификации ТЗ
    __table_args__ = (
        Index("ix_egrul_cache_task_id", "task_id"),
        Index("ix_egrul_cache_lookup", "input_type", "query_value"),
    )

    def __repr__(self) -> str:
        return f"<EgrulCompanyCache(id={self.id}, type='{self.input_type}', query='{self.query_value}')>"
