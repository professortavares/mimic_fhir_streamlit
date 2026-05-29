"""Data access layer: Returns pandas DataFrames from database queries."""
import pandas as pd
from typing import Optional
import logging
from src.db import get_db_cursor, DatabaseError
from src.queries import queries

logger = logging.getLogger(__name__)


def _convert_null_to_na(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert null/None values to "N/A" in DataFrame.

    Args:
        df: pandas DataFrame

    Returns:
        DataFrame with nulls replaced by "N/A"
    """
    return df.fillna("N/A")


def _format_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Format date and timestamp columns to DD/MM/YYYY format.

    Args:
        df: pandas DataFrame

    Returns:
        DataFrame with formatted dates
    """
    date_columns = ['data_nascimento', 'periodo_inicio', 'periodo_fim', 'performed_date_time']

    for col in date_columns:
        if col in df.columns:
            try:
                df[col] = pd.to_datetime(df[col]).dt.strftime('%d/%m/%Y %H:%M').str.replace(' 00:00', '')
            except Exception:
                # If formatting fails, leave as is
                pass

    return df


def get_patient(identificador: str) -> Optional[pd.DataFrame]:
    """
    Get patient by identifier (exact match).

    Args:
        identificador: Patient identifier

    Returns:
        DataFrame with single patient row, or None if not found

    Raises:
        DatabaseError: If database connection fails
    """
    try:
        with get_db_cursor() as cur:
            query = queries.search_patient()
            cur.execute(query, (identificador,))
            result = cur.fetchall()

            if not result:
                return None

            if len(result) > 1:
                # Multiple records found - this is an error condition
                raise DatabaseError(
                    "Múltiplos registros encontrados para este identificador. "
                    "Entre em contato com o administrador do sistema."
                )

            # Convert to DataFrame
            columns = [desc[0] for desc in cur.description]
            df = pd.DataFrame(result, columns=columns)

            # Apply formatting
            df = _format_dates(df)
            df = _convert_null_to_na(df)

            return df

    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Error fetching patient: {e}")
        raise DatabaseError(
            "Erro ao buscar paciente. Entre em contato com o suporte."
        ) from e


def get_encounters(paciente_id: int) -> pd.DataFrame:
    """
    Get all encounters for a patient.

    Args:
        paciente_id: Patient ID

    Returns:
        DataFrame with encounters (empty DataFrame if none found)

    Raises:
        DatabaseError: If database connection fails
    """
    try:
        with get_db_cursor() as cur:
            query = queries.get_encounters()
            cur.execute(query, (paciente_id,))
            result = cur.fetchall()

            if not result:
                return pd.DataFrame()

            columns = [desc[0] for desc in cur.description]
            df = pd.DataFrame(result, columns=columns)

            df = _format_dates(df)
            df = _convert_null_to_na(df)

            return df

    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Error fetching encounters: {e}")
        raise DatabaseError(
            "Erro ao buscar encontros. Entre em contato com o suporte."
        ) from e


def get_conditions(paciente_id: int) -> pd.DataFrame:
    """
    Get all diagnoses/conditions for a patient.

    Args:
        paciente_id: Patient ID

    Returns:
        DataFrame with conditions (empty DataFrame if none found)

    Raises:
        DatabaseError: If database connection fails
    """
    try:
        with get_db_cursor() as cur:
            query = queries.get_conditions()
            cur.execute(query, (paciente_id,))
            result = cur.fetchall()

            if not result:
                return pd.DataFrame()

            columns = [desc[0] for desc in cur.description]
            df = pd.DataFrame(result, columns=columns)

            df = _convert_null_to_na(df)

            return df

    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Error fetching conditions: {e}")
        raise DatabaseError(
            "Erro ao buscar diagnósticos. Entre em contato com o suporte."
        ) from e


def get_procedures(paciente_id: int) -> pd.DataFrame:
    """
    Get all procedures for a patient.

    Args:
        paciente_id: Patient ID

    Returns:
        DataFrame with procedures (empty DataFrame if none found)

    Raises:
        DatabaseError: If database connection fails
    """
    try:
        with get_db_cursor() as cur:
            query = queries.get_procedures()
            cur.execute(query, (paciente_id,))
            result = cur.fetchall()

            if not result:
                return pd.DataFrame()

            columns = [desc[0] for desc in cur.description]
            df = pd.DataFrame(result, columns=columns)

            df = _format_dates(df)
            df = _convert_null_to_na(df)

            return df

    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Error fetching procedures: {e}")
        raise DatabaseError(
            "Erro ao buscar procedimentos. Entre em contato com o suporte."
        ) from e
