"""Tests for UI module."""
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from src.ui import (
    _convert_null_to_na,
    _format_dates,
    display_patient_summary,
    display_counters,
    display_dataframe,
    display_error,
    display_info,
)


class TestUIHelpers:
    """Test UI helper functions."""

    @patch('src.ui.st.metric')
    def test_display_patient_summary(self, mock_metric):
        """Test patient summary display."""
        patient_df = pd.DataFrame({
            'nome_familia': ['Silva'],
            'data_nascimento': ['15/05/1990'],
            'genero': ['M'],
            'raca': ['Caucasiano'],
            'estado_civil': ['Casado'],
            'idioma': ['Português'],
            'organizacao_id': ['Hospital A'],
        })

        display_patient_summary(patient_df)

        # Verify st.metric was called for each field
        assert mock_metric.call_count > 0

    @patch('src.ui.st.metric')
    def test_display_counters(self, mock_metric):
        """Test counter badges display."""
        display_counters(5, 10, 15)

        # Verify st.metric was called 3 times (for 3 counters)
        assert mock_metric.call_count == 3

    @patch('src.ui.st.error')
    def test_display_error(self, mock_error):
        """Test error message display."""
        display_error("Test error message")
        mock_error.assert_called_once()

    @patch('src.ui.st.info')
    def test_display_info(self, mock_info):
        """Test info message display."""
        display_info("Test info message")
        mock_info.assert_called_once()

    @patch('src.ui.st.dataframe')
    @patch('src.ui.st.download_button')
    @patch('src.ui.st.subheader')
    def test_display_dataframe(self, mock_header, mock_download, mock_df):
        """Test DataFrame display with export."""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c'],
        })

        display_dataframe("Test Table", df, include_export=True, export_name="test")

        # Verify display components were called
        mock_header.assert_called_once()
        mock_df.assert_called_once()
        mock_download.assert_called_once()

    @patch('src.ui.st.dataframe')
    @patch('src.ui.st.subheader')
    def test_display_empty_dataframe(self, mock_header, mock_df):
        """Test empty DataFrame display."""
        df = pd.DataFrame()

        display_dataframe("Empty Table", df)

        # Should display subheader but not the empty dataframe
        mock_header.assert_called_once()
        # Should not call st.dataframe for empty df
        # (would show info message instead in actual implementation)


class TestUIInputs:
    """Test UI input functions."""

    @patch('src.ui.st.text_input')
    def test_get_patient_identifier_input(self, mock_input):
        """Test patient identifier input."""
        from src.ui import get_patient_identifier_input
        mock_input.return_value = "PT001"

        result = get_patient_identifier_input()

        assert result == "PT001"
        mock_input.assert_called_once()

    @patch('src.ui.st.button')
    def test_get_search_button(self, mock_button):
        """Test search button."""
        from src.ui import get_search_button
        mock_button.return_value = True

        result = get_search_button()

        assert result is True
        mock_button.assert_called_once()

    @patch('src.ui.st.button')
    def test_get_new_search_button(self, mock_button):
        """Test new search button."""
        from src.ui import get_new_search_button
        mock_button.return_value = True

        result = get_new_search_button()

        assert result is True
        mock_button.assert_called_once()
