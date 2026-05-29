"""Tests for repository module."""
import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from src.repository import (
    _convert_null_to_na,
    _format_dates,
    get_patient,
    get_encounters,
    get_conditions,
    get_procedures,
)
from src.db import DatabaseError


class TestNullConversion:
    """Test null to 'N/A' conversion."""

    def test_null_conversion(self):
        """Test that None/NaN values are converted to 'N/A'."""
        df = pd.DataFrame({
            'nome': ['João', None, 'Maria'],
            'idade': [30, 25, None],
        })

        result = _convert_null_to_na(df)

        assert result.loc[1, 'nome'] == 'N/A'
        assert result.loc[2, 'idade'] == 'N/A'
        assert result.loc[0, 'nome'] == 'João'

    def test_null_conversion_empty_dataframe(self):
        """Test null conversion on empty DataFrame."""
        df = pd.DataFrame()
        result = _convert_null_to_na(df)
        assert result.empty


class TestDateFormatting:
    """Test date formatting."""

    def test_date_formatting(self):
        """Test that dates are formatted as DD/MM/YYYY."""
        df = pd.DataFrame({
            'data_nascimento': pd.to_datetime(['1990-05-15', '1985-12-25']),
            'nome': ['João', 'Maria'],
        })

        result = _format_dates(df)

        assert result.loc[0, 'data_nascimento'] == '15/05/1990'
        assert result.loc[1, 'data_nascimento'] == '25/12/1985'

    def test_timestamp_formatting(self):
        """Test that timestamps are formatted with time stripped when midnight."""
        df = pd.DataFrame({
            'periodo_inicio': pd.to_datetime(['2024-05-15 14:30:00', '2024-12-25 00:00:00']),
        })

        result = _format_dates(df)

        assert '14:30' in result.loc[0, 'periodo_inicio']
        assert '00:00' not in result.loc[1, 'periodo_inicio']


class TestRepositoryFunctions:
    """Test data access functions with mocked database."""

    @patch('src.repository.get_db_cursor')
    def test_get_patient_found(self, mock_cursor):
        """Test get_patient when patient is found."""
        # Mock cursor and fetchall
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (1, 'PT001', 'Silva', 'M', '1990-05-15', 'Caucasiano', 'Casado', 'Português', 'Hospital A')
        ]
        mock_cur.description = [
            ('id',), ('identificador',), ('nome_familia',), ('genero',),
            ('data_nascimento',), ('raca',), ('estado_civil',), ('idioma',), ('organizacao_id',)
        ]
        mock_cursor.return_value.__enter__.return_value = mock_cur

        result = get_patient('PT001')

        assert result is not None
        assert len(result) == 1
        assert result.iloc[0]['identificador'] == 'PT001'
        assert result.iloc[0]['nome_familia'] == 'Silva'

    @patch('src.repository.get_db_cursor')
    def test_get_patient_not_found(self, mock_cursor):
        """Test get_patient when patient is not found."""
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_cursor.return_value.__enter__.return_value = mock_cur

        result = get_patient('NOTFOUND')

        assert result is None

    @patch('src.repository.get_db_cursor')
    def test_get_patient_multiple_records(self, mock_cursor):
        """Test get_patient when multiple records found (error condition)."""
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (1, 'PT001', 'Silva', 'M', '1990-05-15', 'Caucasiano', 'Casado', 'Português', 'Hospital A'),
            (2, 'PT001', 'Silva2', 'F', '1985-12-25', 'Afro', 'Solteiro', 'Inglês', 'Hospital B'),
        ]
        mock_cur.description = [
            ('id',), ('identificador',), ('nome_familia',), ('genero',),
            ('data_nascimento',), ('raca',), ('estado_civil',), ('idioma',), ('organizacao_id',)
        ]
        mock_cursor.return_value.__enter__.return_value = mock_cur

        with pytest.raises(DatabaseError, match="Múltiplos registros"):
            get_patient('PT001')

    @patch('src.repository.get_db_cursor')
    def test_get_encounters_empty(self, mock_cursor):
        """Test get_encounters when no encounters found."""
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_cursor.return_value.__enter__.return_value = mock_cur

        result = get_encounters(1)

        assert result.empty

    @patch('src.repository.get_db_cursor')
    def test_get_conditions_with_data(self, mock_cursor):
        """Test get_conditions with sample data."""
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (1, 1, 1, 'ICD-10', 'E11.9', 'Type 2 Diabetes'),
            (2, 1, 1, 'SNOMED', '73211009', 'Diabetes mellitus'),
        ]
        mock_cur.description = [
            ('id',), ('paciente_id',), ('encontro_id',), ('code_system',), ('code_value',), ('code_display',)
        ]
        mock_cursor.return_value.__enter__.return_value = mock_cur

        result = get_conditions(1)

        assert len(result) == 2
        assert result.iloc[0]['code_display'] == 'Type 2 Diabetes'

    @patch('src.repository.get_db_cursor')
    def test_database_error_handling(self, mock_cursor):
        """Test error handling when database is unavailable."""
        mock_cursor.return_value.__enter__.side_effect = DatabaseError("Connection failed")

        with pytest.raises(DatabaseError):
            get_patient('PT001')
