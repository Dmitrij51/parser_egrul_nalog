"""Модуль инициализации подключения к базе данных SQLAlchemy согласно стандартам команды"""

from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

from src.config import db_settings
from src.logger import parser_log


# Базовый класс модели с автоматическим наследованием временных меток
class Base(DeclarativeBase):
    """Абстрактный базовый класс для всех ORM-моделей проекта."""
    
    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


# 2. Настройка движка с пулом соединений
engine = create_engine(
    db_settings.database_url,
    echo=False,           # Не спамить SQL в логи
    pool_pre_ping=True,   # Проверять соединение перед использованием
    pool_size=5,          # Базовый размер пула
    max_overflow=10,      # Дополнительных соединений сверх пула
    pool_recycle=1800,    # Пересоздавать соединения каждые 30 мин
    pool_timeout=60,      # Ждать соединение не более 60 сек
    connect_args={
        "connect_timeout": 30,  # Таймаут на установку соединения (передается в pyodbc)
    },
)

# Фабрика сессий
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,  # Объекты доступны после коммита без доп. запросов
    autoflush=False,         # Не сбросить изменения автоматически
    autocommit=False,        # Не коммитить автоматически
)


# Получение сессии всегда через контекст с авто-коммитом
def get_db() -> Generator[Session, None, None]:
    """Генератор для управления сессией БД.

    Сам выполняет коммит при успехе или откат при ошибке.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Функция явного освобождения пула при завершении программы
def close_db() -> None:
    """Явно освобождает пул соединений при остановке приложения."""
    try:
        engine.dispose()
    except Exception as e:
        parser_log.warning(f"Ошибка при закрытии БД: {e}")