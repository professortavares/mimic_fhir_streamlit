"""
Clinical Patient Dashboard - Streamlit Application
Main entry point for the patient information dashboard.
"""
import streamlit as st
import logging
from src.ui import (
    display_header,
    display_patient_summary,
    display_counters,
    display_dataframe,
    display_error,
    display_info,
    get_patient_identifier_input,
    get_search_button,
    get_new_search_button,
)
from src.repository import (
    get_patient,
    get_encounters,
    get_conditions,
    get_procedures,
)
from src.db import DatabaseError
from src.config import get_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
display_header()

# Initialize session state
if 'patient_found' not in st.session_state:
    st.session_state.patient_found = False
    st.session_state.patient_data = None
    st.session_state.patient_id = None


def validate_configuration():
    """Validate that all required configuration is present."""
    try:
        config = get_config()
        return True
    except ValueError as e:
        display_error(str(e))
        st.stop()
        return False


def search_patient(identificador: str):
    """
    Search for a patient by identifier.

    Args:
        identificador: Patient identifier
    """
    if not identificador or identificador.strip() == "":
        display_info("Digite um identificador de paciente para buscar.")
        return

    try:
        # Search for patient
        patient_df = get_patient(identificador)

        if patient_df is None:
            display_error(
                "Paciente não encontrado. Verifique o identificador e tente novamente."
            )
            st.session_state.patient_found = False
            return

        # Patient found
        st.session_state.patient_found = True
        st.session_state.patient_data = patient_df
        st.session_state.patient_id = patient_df.iloc[0]['id']
        logger.info(f"Patient search successful: ID={st.session_state.patient_id}")

    except DatabaseError as e:
        display_error(str(e))
        st.session_state.patient_found = False
        logger.error(f"Database error during patient search: {e}")
    except Exception as e:
        display_error(
            "Erro inesperado ao buscar paciente. Entre em contato com o suporte."
        )
        st.session_state.patient_found = False
        logger.error(f"Unexpected error during patient search: {e}")


def display_patient_data():
    """Display patient data after successful search."""
    if not st.session_state.patient_found or st.session_state.patient_data is None:
        return

    try:
        patient_df = st.session_state.patient_data
        patient_id = st.session_state.patient_id

        # Display patient summary
        st.subheader("📋 Resumo do Paciente")
        display_patient_summary(patient_df)

        st.divider()

        # Fetch related data
        encounters_df = get_encounters(patient_id)
        conditions_df = get_conditions(patient_id)
        procedures_df = get_procedures(patient_id)

        # Display counters
        st.subheader("📊 Indicadores")
        display_counters(
            len(encounters_df),
            len(conditions_df),
            len(procedures_df)
        )

        st.divider()

        # Display encounters
        st.subheader("🏥 Encontros")
        if encounters_df.empty:
            st.info("Nenhum encontro registrado")
        else:
            st.dataframe(encounters_df, use_container_width=True)
            csv_data = encounters_df.to_csv(index=False)
            patient_id_str = patient_df.iloc[0]['identificador']
            export_filename = f"patient_{patient_id_str}_encounters.csv"
            st.download_button(
                label="📥 Exportar Encontros (CSV)",
                data=csv_data,
                file_name=export_filename,
                mime="text/csv"
            )

        st.divider()

        # Display diagnoses grouped by encounter
        st.subheader("📋 Diagnósticos/Condições")
        if conditions_df.empty:
            st.info("Nenhum diagnóstico registrado")
        else:
            # Group by encounter_id
            grouped_conditions = conditions_df.groupby('encontro_id', dropna=False)

            for encontro_id, group in grouped_conditions:
                if pd.isna(encontro_id) or encontro_id == "N/A":
                    st.markdown("**Não Associados a Encontro**")
                else:
                    encounter_info = encounters_df[encounters_df['id'] == encontro_id]
                    if not encounter_info.empty:
                        tipo = encounter_info.iloc[0]['tipo']
                        periodo = encounter_info.iloc[0]['periodo_inicio']
                        st.markdown(f"**Encontro: {tipo} ({periodo})**")
                    else:
                        st.markdown(f"**Encontro ID: {encontro_id}**")

                # Display conditions for this encounter
                display_cols = ['code_value', 'code_display', 'code_system']
                st.dataframe(group[display_cols], use_container_width=True)

            csv_data = conditions_df.to_csv(index=False)
            patient_id_str = patient_df.iloc[0]['identificador']
            export_filename = f"patient_{patient_id_str}_diagnoses.csv"
            st.download_button(
                label="📥 Exportar Diagnósticos (CSV)",
                data=csv_data,
                file_name=export_filename,
                mime="text/csv"
            )

        st.divider()

        # Display procedures grouped by encounter
        st.subheader("🔧 Procedimentos")
        if procedures_df.empty:
            st.info("Nenhum procedimento registrado")
        else:
            # Group by encounter_id
            grouped_procedures = procedures_df.groupby('encontro_id', dropna=False)

            for encontro_id, group in grouped_procedures:
                if pd.isna(encontro_id) or encontro_id == "N/A":
                    st.markdown("**Não Associados a Encontro**")
                else:
                    encounter_info = encounters_df[encounters_df['id'] == encontro_id]
                    if not encounter_info.empty:
                        tipo = encounter_info.iloc[0]['tipo']
                        periodo = encounter_info.iloc[0]['periodo_inicio']
                        st.markdown(f"**Encontro: {tipo} ({periodo})**")
                    else:
                        st.markdown(f"**Encontro ID: {encontro_id}**")

                # Display procedures for this encounter
                display_cols = ['code_value', 'code_display', 'status', 'performed_date_time']
                st.dataframe(group[display_cols], use_container_width=True)

            csv_data = procedures_df.to_csv(index=False)
            patient_id_str = patient_df.iloc[0]['identificador']
            export_filename = f"patient_{patient_id_str}_procedures.csv"
            st.download_button(
                label="📥 Exportar Procedimentos (CSV)",
                data=csv_data,
                file_name=export_filename,
                mime="text/csv"
            )

    except DatabaseError as e:
        display_error(str(e))
        logger.error(f"Database error displaying patient data: {e}")
    except Exception as e:
        display_error(
            "Erro ao exibir dados do paciente. Entre em contato com o suporte."
        )
        logger.error(f"Unexpected error displaying patient data: {e}")


def main():
    """Main application flow."""
    # Validate configuration
    if not validate_configuration():
        return

    # Search section
    st.subheader("🔍 Buscar Paciente")

    col1, col2 = st.columns([3, 1])
    with col1:
        patient_id_input = get_patient_identifier_input()
    with col2:
        st.write("")  # Spacing
        search_clicked = get_search_button()

    # Handle search
    if search_clicked:
        search_patient(patient_id_input)

    # Display patient data if found
    if st.session_state.patient_found:
        display_patient_data()

        # New search button
        st.divider()
        if get_new_search_button():
            st.session_state.patient_found = False
            st.session_state.patient_data = None
            st.session_state.patient_id = None
            st.rerun()


if __name__ == "__main__":
    # Import pandas for use in main
    import pandas as pd
    main()
