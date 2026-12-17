"""Environment-driven MySQL 8.0+ connection and SQLAlchemy engine utilities.

Reads database credentials exclusively from environment variables or a local
`.env` file (never hardcoded). Handles missing drivers, missing credentials,
and unreachable MySQL instances gracefully.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - handled gracefully when dotenv is missing
    load_dotenv = None

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError:  # pragma: no cover
    mysql = None
    MySQLError = Exception

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import Engine, URL
except ImportError:  # pragma: no cover
    create_engine = None
    text = None
    Engine = Any
    URL = None


@dataclass(frozen=True)
class DatabaseConfig:
    """Immutable MySQL connection configuration loaded from environment variables."""

    host: str
    port: int
    user: str
    password: str
    database: str


def load_db_config(
    env_file: str | Path | None = Path(".env"),
    override: bool = False,
) -> DatabaseConfig:
    """Load MySQL configuration from `.env` and environment variables.

    Raises:
        ValueError: If required credentials (`MYSQL_USER`, `MYSQL_PASSWORD`) are absent.
    """
    if env_file is not None:
        env_path = Path(env_file)
        if env_path.is_file():
            if load_dotenv is None:
                raise ImportError(
                    "python-dotenv is required to read '.env'. "
                    "Install dependencies via: pip install -r requirements.txt"
                )
            load_dotenv(dotenv_path=env_path, override=override)

    host = os.getenv("MYSQL_HOST", "localhost").strip()
    port_raw = os.getenv("MYSQL_PORT", "3306").strip()
    user = os.getenv("MYSQL_USER", "").strip()
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "financial_fraud_db").strip()

    if not user or not password:
        raise ValueError(
            "MySQL credentials are not configured. Copy '.env.example' to '.env' "
            "and set MYSQL_USER and MYSQL_PASSWORD (never hardcode credentials)."
        )

    try:
        port = int(port_raw)
    except ValueError as exc:
        raise ValueError(f"Invalid MYSQL_PORT value '{port_raw}': must be an integer.") from exc

    return DatabaseConfig(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
    )


def get_mysql_connection(
    config: DatabaseConfig | None = None,
    include_database: bool = True,
) -> Any:
    """Create and return an active `mysql.connector` connection."""
    if mysql is None:
        raise ImportError(
            "mysql-connector-python is not installed. "
            "Install dependencies via: pip install -r requirements.txt"
        )

    cfg = config or load_db_config()
    connect_kwargs: dict[str, Any] = {
        "host": cfg.host,
        "port": cfg.port,
        "user": cfg.user,
        "password": cfg.password,
        "charset": "utf8mb4",
        "use_pure": True,
    }
    if include_database:
        connect_kwargs["database"] = cfg.database

    try:
        return mysql.connector.connect(**connect_kwargs)
    except MySQLError as exc:
        raise ConnectionError(
            f"Failed to connect to MySQL at {cfg.host}:{cfg.port} "
            f"(database={cfg.database if include_database else '<none>'}): {exc}"
        ) from exc


def create_sqlalchemy_engine(
    config: DatabaseConfig | None = None,
    echo: bool = False,
) -> Engine:
    """Create a SQLAlchemy Engine backed by `mysql-connector-python`."""
    if create_engine is None or URL is None:
        raise ImportError(
            "SQLAlchemy is not installed. "
            "Install dependencies via: pip install -r requirements.txt"
        )

    cfg = config or load_db_config()
    connection_url = URL.create(
        drivername="mysql+mysqlconnector",
        username=cfg.user,
        password=cfg.password,
        host=cfg.host,
        port=cfg.port,
        database=cfg.database,
        query={"charset": "utf8mb4"},
    )
    return create_engine(connection_url, echo=echo, pool_pre_ping=True)


def close_connection(conn: Any) -> None:
    """Safely close a MySQL connection if it is open."""
    if conn is not None:
        try:
            if hasattr(conn, "is_connected") and not conn.is_connected():
                return
            conn.close()
        except Exception:
            pass


def dispose_engine(engine: Engine | None) -> None:
    """Safely dispose of a SQLAlchemy engine pool."""
    if engine is not None and hasattr(engine, "dispose"):
        engine.dispose()


def test_connection(
    config: DatabaseConfig | None = None,
    include_database: bool = True,
) -> dict[str, Any]:
    """Verify MySQL connectivity and return diagnostic status without exposing secrets."""
    conn = None
    try:
        cfg = config or load_db_config()
        conn = get_mysql_connection(cfg, include_database=include_database)
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION(), DATABASE()")
        version, active_db = cursor.fetchone()
        cursor.close()
        return {
            "connected": True,
            "host": cfg.host,
            "port": cfg.port,
            "database": active_db,
            "mysql_version": version,
            "error": None,
        }
    except Exception as exc:
        return {
            "connected": False,
            "database": config.database if config else None,
            "mysql_version": None,
            "error": str(exc),
        }
    finally:
        close_connection(conn)
