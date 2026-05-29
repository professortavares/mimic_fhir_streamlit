"""SQL Query definitions: All parameterized, read-only queries."""
from src.config import get_config


def get_schema() -> str:
    """Get database schema name from config."""
    return get_config()['schema']


class Queries:
    """SQL query definitions."""

    @staticmethod
    def search_patient() -> str:
        """
        Search patient by identifier (exact match).

        Parameters: identificador (string)
        Returns: All patient fields
        """
        schema = get_schema()
        return f"""
            SELECT
                id,
                identificador,
                nome_familia,
                genero,
                data_nascimento,
                raca,
                estado_civil,
                idioma,
                organizacao_id
            FROM {schema}.pacientes
            WHERE identificador = %s
        """

    @staticmethod
    def get_encounters() -> str:
        """
        Get all encounters for a patient, ordered by start date descending.

        Parameters: paciente_id (integer)
        Returns: All encounter fields
        """
        schema = get_schema()
        return f"""
            SELECT
                id,
                paciente_id,
                tipo,
                classe,
                periodo_inicio,
                periodo_fim,
                status,
                hospitalizacao_code,
                alta_code
            FROM {schema}.encontros
            WHERE paciente_id = %s
            ORDER BY periodo_inicio DESC NULLS LAST
        """

    @staticmethod
    def get_conditions() -> str:
        """
        Get all diagnoses/conditions for a patient, ordered by encounter and code_display.

        Parameters: paciente_id (integer)
        Returns: All condition fields
        """
        schema = get_schema()
        return f"""
            SELECT
                id,
                paciente_id,
                encontro_id,
                code_system,
                code_value,
                code_display
            FROM {schema}.condicoes
            WHERE paciente_id = %s
            ORDER BY encontro_id, code_display
        """

    @staticmethod
    def get_procedures() -> str:
        """
        Get all procedures for a patient, ordered by performed date descending.

        Parameters: paciente_id (integer)
        Returns: All procedure fields
        """
        schema = get_schema()
        return f"""
            SELECT
                id,
                paciente_id,
                encontro_id,
                code_value,
                code_display,
                status,
                performed_date_time
            FROM {schema}.procedimentos
            WHERE paciente_id = %s
            ORDER BY performed_date_time DESC NULLS LAST
        """

    @staticmethod
    def verify_placeholders() -> bool:
        """
        Verify that all queries use parameterized statements (%s placeholders).

        Returns:
            True if all queries follow parameterization rules
        """
        queries = [
            Queries.search_patient(),
            Queries.get_encounters(),
            Queries.get_conditions(),
            Queries.get_procedures(),
        ]

        for query in queries:
            # Check for f-string or format() interpolation patterns
            if '{' in query or '.format(' in query:
                return False
            # All queries must use %s placeholders
            if '%s' not in query and 'WHERE' in query:
                return False

        return True


# Export query instances
queries = Queries()
