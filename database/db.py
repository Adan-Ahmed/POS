from __future__ import annotations

import os

import pyodbc


class Database:
    _instance: "Database | None" = None

    SERVER = os.getenv("POS_SQL_SERVER", r"DESKTOP-LK7C1B6\SQLEXPRESS")
    DATABASE_NAME = os.getenv("POS_SQL_DATABASE", "POS_DB")
    USERNAME = os.getenv("POS_SQL_UID")
    PASSWORD = os.getenv("POS_SQL_PWD")
    USE_TRUSTED_CONNECTION = os.getenv("POS_SQL_TRUSTED_CONNECTION", "true").lower() in {"1", "true", "yes"}

    def __init__(self) -> None:
        self._conn: pyodbc.Connection | None = None

    def _build_connection_string(self, database_name: str) -> str:
        if self.USERNAME and self.PASSWORD:
            return (
                "DRIVER={ODBC Driver 17 for SQL Server};"
                f"SERVER={self.SERVER};"
                f"DATABASE={database_name};"
                f"UID={self.USERNAME};"
                f"PWD={self.PASSWORD};"
                "TrustServerCertificate=yes;"
            )

        return (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            f"SERVER={self.SERVER};"
            f"DATABASE={database_name};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )

    @property
    def CONNECTION_STRING(self) -> str:
        return self._build_connection_string(self.DATABASE_NAME)

    @property
    def MASTER_CONNECTION_STRING(self) -> str:
        return self._build_connection_string("master")

    def __new__(cls) -> "Database":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._conn = None
        return cls._instance

    @property
    def conn(self) -> pyodbc.Connection:
        if self._conn is None:
            try:
                self._conn = pyodbc.connect(self.CONNECTION_STRING, autocommit=False)
            except pyodbc.Error as exc:
                if self._should_create_database(exc):
                    self._create_database_if_missing()
                    self._conn = pyodbc.connect(self.CONNECTION_STRING, autocommit=False)
                else:
                    raise
        return self._conn

    def cursor(self) -> pyodbc.Cursor:
        return self.conn.cursor()

    def commit(self) -> None:
        self.conn.commit()

    def rollback(self) -> None:
        self.conn.rollback()

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def _should_create_database(self, exc: pyodbc.Error) -> bool:
        message = str(exc).lower()
        return "cannot open database" in message or "database does not exist" in message or "database 'pos_db'" in message

    def _create_database_if_missing(self) -> None:
        conn = pyodbc.connect(self.MASTER_CONNECTION_STRING, autocommit=True)
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                IF DB_ID(?) IS NULL
                    CREATE DATABASE [POS_DB]
                """,
                (self.DATABASE_NAME,),
            )
        finally:
            conn.close()


db = Database()
