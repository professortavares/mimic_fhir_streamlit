"""Configuration module: Load and validate environment variables."""
import os
import re
from typing import Dict, Optional
from dotenv import load_dotenv


def load_env() -> None:
    """Load environment variables from .env file."""
    load_dotenv()


def validate_schema_name(schema: str) -> bool:
    """
    Validate schema name against SQL identifier pattern.

    Rules: [a-zA-Z_][a-zA-Z0-9_]*
    """
    pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
    return bool(re.match(pattern, schema))


def get_config() -> Dict[str, str]:
    """
    Load and validate required environment variables.

    Returns:
        Dictionary with database configuration

    Raises:
        ValueError: If required variables are missing or invalid
    """
    load_env()

    required_vars = [
        'POSTGRES_HOST',
        'POSTGRES_PORT',
        'POSTGRES_DB',
        'POSTGRES_USER',
        'POSTGRES_PASSWORD',
        'POSTGRES_SCHEMA',
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        error_msg = "Erro de configuração: As seguintes variáveis não foram definidas. Verifique o arquivo .env:\n"
        for var in missing_vars:
            error_msg += f"  - {var}\n"
        raise ValueError(error_msg)

    config = {
        'host': os.getenv('POSTGRES_HOST'),
        'port': os.getenv('POSTGRES_PORT'),
        'database': os.getenv('POSTGRES_DB'),
        'user': os.getenv('POSTGRES_USER'),
        'password': os.getenv('POSTGRES_PASSWORD'),
        'schema': os.getenv('POSTGRES_SCHEMA'),
    }

    # Validate schema name
    if not validate_schema_name(config['schema']):
        raise ValueError(
            f"Erro de configuração: Schema '{config['schema']}' inválido. "
            f"Use apenas letras, números e underscore."
        )

    return config


if __name__ == '__main__':
    try:
        cfg = get_config()
        print("✓ Configuração válida")
        print(f"  Host: {cfg['host']}")
        print(f"  Port: {cfg['port']}")
        print(f"  Database: {cfg['database']}")
        print(f"  Schema: {cfg['schema']}")
    except ValueError as e:
        print(f"✗ Erro: {e}")
