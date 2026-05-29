"""Tests for config module."""
import pytest
import os
from unittest.mock import patch
from src.config import validate_schema_name, get_config


class TestSchemaValidation:
    """Test schema name validation."""

    def test_valid_schema_names(self):
        """Test valid schema name patterns."""
        assert validate_schema_name("public") is True
        assert validate_schema_name("_private") is True
        assert validate_schema_name("schema123") is True
        assert validate_schema_name("SCHEMA") is True
        assert validate_schema_name("my_schema_name") is True

    def test_invalid_schema_names(self):
        """Test invalid schema name patterns."""
        assert validate_schema_name("123schema") is False
        assert validate_schema_name("-invalid") is False
        assert validate_schema_name("my-schema") is False
        assert validate_schema_name("schema.name") is False
        assert validate_schema_name("") is False


class TestConfigValidation:
    """Test configuration loading and validation."""

    @patch.dict(os.environ, {
        'POSTGRES_HOST': 'localhost',
        'POSTGRES_PORT': '5432',
        'POSTGRES_DB': 'testdb',
        'POSTGRES_USER': 'testuser',
        'POSTGRES_PASSWORD': 'testpass',
        'POSTGRES_SCHEMA': 'public',
    })
    def test_valid_config(self):
        """Test loading valid configuration."""
        config = get_config()
        assert config['host'] == 'localhost'
        assert config['port'] == '5432'
        assert config['database'] == 'testdb'
        assert config['user'] == 'testuser'
        assert config['password'] == 'testpass'
        assert config['schema'] == 'public'

    @patch.dict(os.environ, {
        'POSTGRES_HOST': 'localhost',
        'POSTGRES_PORT': '5432',
        'POSTGRES_DB': 'testdb',
        'POSTGRES_USER': 'testuser',
        'POSTGRES_PASSWORD': 'testpass',
        'POSTGRES_SCHEMA': '123invalid',
    }, clear=True)
    def test_invalid_schema_in_config(self):
        """Test that invalid schema name raises error."""
        with pytest.raises(ValueError, match="inválido"):
            get_config()

    @patch.dict(os.environ, {
        'POSTGRES_HOST': 'localhost',
        'POSTGRES_PORT': '5432',
        'POSTGRES_DB': 'testdb',
        'POSTGRES_SCHEMA': 'public',
        'POSTGRES_USER': '',
        'POSTGRES_PASSWORD': '',
    }, clear=False)
    def test_missing_env_variables(self):
        """Test that missing variables raise error."""
        with pytest.raises(ValueError, match="não foram definidas"):
            get_config()
