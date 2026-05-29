"""Tests for queries module."""
import pytest
from unittest.mock import patch
from src.queries import Queries


class TestQueryParameterization:
    """Test that all queries use parameterized statements."""

    @patch('src.queries.get_schema', return_value='public')
    def test_search_patient_uses_placeholders(self, mock_schema):
        """Test that search_patient query uses %s placeholder."""
        query = Queries.search_patient()
        assert '%s' in query
        assert 'WHERE identificador = %s' in query
        assert '{' not in query  # No f-strings
        assert '.format(' not in query  # No format()

    @patch('src.queries.get_schema', return_value='public')
    def test_get_encounters_uses_placeholders(self, mock_schema):
        """Test that get_encounters query uses %s placeholder."""
        query = Queries.get_encounters()
        assert '%s' in query
        assert 'WHERE paciente_id = %s' in query
        assert '{' not in query
        assert '.format(' not in query

    @patch('src.queries.get_schema', return_value='public')
    def test_get_conditions_uses_placeholders(self, mock_schema):
        """Test that get_conditions query uses %s placeholder."""
        query = Queries.get_conditions()
        assert '%s' in query
        assert 'WHERE paciente_id = %s' in query
        assert '{' not in query
        assert '.format(' not in query

    @patch('src.queries.get_schema', return_value='public')
    def test_get_procedures_uses_placeholders(self, mock_schema):
        """Test that get_procedures query uses %s placeholder."""
        query = Queries.get_procedures()
        assert '%s' in query
        assert 'WHERE paciente_id = %s' in query
        assert '{' not in query
        assert '.format(' not in query

    @patch('src.queries.get_schema', return_value='public')
    def test_all_queries_read_only(self, mock_schema):
        """Test that all queries are SELECT-only (read-only)."""
        queries = [
            Queries.search_patient(),
            Queries.get_encounters(),
            Queries.get_conditions(),
            Queries.get_procedures(),
        ]

        for query in queries:
            assert query.strip().upper().startswith('SELECT')
            assert 'INSERT' not in query.upper()
            assert 'UPDATE' not in query.upper()
            assert 'DELETE' not in query.upper()
            assert 'DROP' not in query.upper()
            assert 'ALTER' not in query.upper()

    @patch('src.queries.get_schema', return_value='public')
    def test_verify_placeholders_function(self, mock_schema):
        """Test the verify_placeholders function."""
        assert Queries.verify_placeholders() is True
