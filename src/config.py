"""Модуль конфигурации подключения к базе данных MS SQL Server."""

from typing import Final
from urllib.parse import quote_plus
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DbSettings(BaseSettings):
    """Настройки подключения к базе данных MS SQL Server.

    Автоматически считывает переменные окружения из файла .env
    и генерирует DSN-строку для подключения через SQLAlchemy.

    Attributes:
        db_server: Имя хоста или IP-адрес сервера базы данных.
        db_name: Название целевой базы данных.
        db_user: Имя пользователя для аутентификации.
        db_password: Пароль пользователя.
        db_port: Сетевой порт MS SQL (по умолчанию 1433).
        db_driver: Название установленного в системе ODBC-драйвера.
    """

    model_config: SettingsConfigDict = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Обязательные параметры
    db_server: str = Field(
        ...,
        description="Хост базы данных (например, localhost)",
    )
    db_name: str = Field(
        ...,
        description="Имя базы данных",
    )
    db_user: str = Field(
        ...,
        description="Пользователь БД",
    )
    db_password: str = Field(
        ...,
        description="Пароль пользователя БД",
    )
    
    # Опциональные параметры с дефолтными значениями
    db_port: int = Field(
        default=1433,
        description="Порт MS SQL",
    )
    db_driver: str = Field(
        default="ODBC Driver 17 for SQL Server",
        description="Название ODBC-драйвера в системе",
    )

    @computed_field
    @property
    def database_url(self) -> str:
        """Динамически собирает экранированную DSN-строку (URL) для SQLAlchemy.

        Преобразует спецсимволы в пароле с помощью quote_plus и подготавливает
        название ODBC-драйвера для безопасного формирования URL подключения.

        Returns:
            str: Сформированная DSN-строка в формате:
                mssql+pyodbc://user:password@host:port/dbname?driver=Driver+Name
        """
        safe_password: str = quote_plus(self.db_password)
        escaped_driver: str = self.db_driver.replace(" ", "+")

        return (
            f"mssql+pyodbc://{self.db_user}:{safe_password}@"
            f"{self.db_server}:{self.db_port}/{self.db_name}?"
            f"driver={escaped_driver}"
        )


# Настройка для импорта в другие модули
db_settings: Final[DbSettings] = DbSettings()