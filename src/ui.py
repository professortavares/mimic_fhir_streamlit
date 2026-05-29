"""UI module: Streamlit UI components and helpers."""
import streamlit as st
from datetime import datetime
import pandas as pd


def display_header():
    """Display page header."""
    st.set_page_config(
        page_title="Dashboard do Paciente",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.title("🏥 Dashboard do Paciente")
    st.markdown("Consulte informações clínicas de pacientes.")


def display_patient_summary(patient_df: pd.DataFrame):
    """
    Display patient summary card.

    Args:
        patient_df: DataFrame with single patient row
    """
    if patient_df is None or patient_df.empty:
        return

    patient = patient_df.iloc[0]

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Nome", patient.get('nome_familia', 'N/A'))
        st.metric("Data Nascimento", patient.get('data_nascimento', 'N/A'))
        st.metric("Gênero", patient.get('genero', 'N/A'))

    with col2:
        st.metric("Raça", patient.get('raca', 'N/A'))
        st.metric("Estado Civil", patient.get('estado_civil', 'N/A'))
        st.metric("Idioma", patient.get('idioma', 'N/A'))

    st.metric("Organização", patient.get('organizacao_id', 'N/A'))


def display_counters(encounters_count: int, conditions_count: int, procedures_count: int):
    """
    Display counter badges.

    Args:
        encounters_count: Number of encounters
        conditions_count: Number of conditions
        procedures_count: Number of procedures
    """
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🏥 Encontros", encounters_count)
    with col2:
        st.metric("📋 Diagnósticos", conditions_count)
    with col3:
        st.metric("🔧 Procedimentos", procedures_count)


def display_dataframe(title: str, df: pd.DataFrame, include_export: bool = False, export_name: str = ""):
    """
    Display a DataFrame as a table with optional CSV export.

    Args:
        title: Section title
        df: pandas DataFrame to display
        include_export: Whether to show CSV export button
        export_name: Name for export file
    """
    st.subheader(title)

    if df.empty:
        st.info(f"Nenhum registro de {title.lower()}")
        return

    st.dataframe(df, use_container_width=True)

    if include_export and not df.empty:
        csv_data = df.to_csv(index=False)
        export_filename = f"{export_name}_{datetime.now().strftime('%Y-%m-%d')}.csv"

        st.download_button(
            label="📥 Exportar CSV",
            data=csv_data,
            file_name=export_filename,
            mime="text/csv"
        )


def display_error(message: str):
    """
    Display error message.

    Args:
        message: Error message to display
    """
    st.error(f"❌ {message}")


def display_info(message: str):
    """
    Display info message.

    Args:
        message: Info message to display
    """
    st.info(f"ℹ️ {message}")


def get_patient_identifier_input() -> str:
    """
    Get patient identifier input from user.

    Returns:
        Patient identifier string
    """
    return st.text_input(
        "Identificador do Paciente",
        placeholder="ex: PT001",
        help="Digite o identificador do paciente (busca exata)"
    )


def get_search_button() -> bool:
    """
    Get search button state.

    Returns:
        True if button clicked
    """
    return st.button("Buscar", type="primary", use_container_width=True)


def get_new_search_button() -> bool:
    """
    Get new search button state.

    Returns:
        True if button clicked
    """
    return st.button("Nova Busca", use_container_width=True)
