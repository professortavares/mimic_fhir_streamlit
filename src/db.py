"""Database module: PostgreSQL connection management."""
import psycopg
from contextlib import contextmanager
from typing import Generator
import logging
from src.config import get_config

logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """Custom database exception."""
    pass


def get_connection():
    """
    Create and return a PostgreSQL connection.

    Returns:
        psycopg.Connection object

    Raises:
        DatabaseError: If connection fails
    """
    try:
        config = get_config()
        conn = psycopg.connect(
            host=config['host'],
            port=config['port'],
            dbname=config['database'],
            user=config['user'],
            password=config['password'],
        )
        logger.debug(f"Connected to {config['host']}:{config['port']}/{config['database']}")
        return conn
    except psycopg.Error as e:
        logger.error(f"Database connection failed: {type(e).__name__}")
        logger.error(f"Error details: {str(e)}")
        logger.error(f"Config: host={config['host']}, port={config['port']}, db={config['database']}, user={config['user']}")
        raise DatabaseError(
            "Não foi possível conectar ao banco de dados. Tente novamente em alguns instantes."
        ) from e
    except Exception as e:
        logger.error(f"Unexpected error connecting to database: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        raise DatabaseError(
            "Erro inesperado ao conectar ao banco de dados. Entre em contato com o suporte."
        ) from e


@contextmanager
def get_db_cursor() -> Generator:
    """
    Context manager for database cursor.

    Usage:
        with get_db_cursor() as cur:
            cur.execute("SELECT * FROM table")

    Yields:
        psycopg.Cursor object

    Raises:
        DatabaseError: If connection or cursor creation fails
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        yield cur
        conn.commit()
    except DatabaseError:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Database cursor error: {e}")
        raise DatabaseError(
            "Erro ao acessar o banco de dados. Entre em contato com o suporte."
        ) from e
    finally:
        if conn:
            conn.close()


def test_connection() -> bool:
    """
    Test database connection.

    Returns:
        True if connection successful, False otherwise
    """
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except DatabaseError:
        return False
