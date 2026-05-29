# Clinical Patient Dashboard

A read-only Streamlit web dashboard for clinical staff to search and view patient information (demographics, encounters, diagnoses, procedures) from PostgreSQL.

## Features

- **Patient Search**: Find patients by identifier (exact match)
- **Patient Summary**: View demographics (name, DOB, gender, race, language, marital status, organization)
- **Medical History**: View encounters, diagnoses, and procedures grouped by encounter
- **Counter Badges**: Display total counts of encounters, diagnoses, and procedures
- **CSV Export**: Export clinical data to CSV for external use
- **Error Handling**: User-friendly error messages in Portuguese
- **Security**: Read-only database access, parameterized queries, credential protection

## Technology Stack

- **Frontend**: Streamlit (Python)
- **Database**: PostgreSQL 12+
- **Backend**: Python 3.12
- **Dependencies**: psycopg3, pandas, python-dotenv, PyYAML, pytest

## Project Structure

```
.
├── app.py                          # Streamlit entry point
├── src/
│   ├── __init__.py
│   ├── config.py                   # Environment variable validation
│   ├── db.py                       # PostgreSQL connection
│   ├── queries.py                  # SQL query definitions
│   ├── repository.py               # Data access layer
│   └── ui.py                       # Streamlit UI components
├── docs/
│   └── dicionario_dados.yaml       # Data dictionary
├── tests/
│   ├── __init__.py
│   ├── test_config.py              # Config validation tests
│   ├── test_queries.py             # Query tests
│   ├── test_repository.py          # Data access tests
│   └── test_ui.py                  # UI component tests
├── Dockerfile                      # Docker image definition
├── docker-compose.yml              # Multi-container setup
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

## Local Setup (Without Docker)

### Prerequisites

- Python 3.12+
- PostgreSQL 12+ (running separately)
- Git

### Installation

1. **Clone repository**:
   ```bash
   git clone <repository-url>
   cd clinical-dashboard
   ```

2. **Create virtual environment**:
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your PostgreSQL credentials
   ```

5. **Run application**:
   ```bash
   streamlit run app.py
   ```

   App opens at `http://localhost:8501`

## Docker Setup (Recommended)

### Prerequisites

- Docker Engine 20+
- Docker Compose 1.29+
- PostgreSQL running externally (with MIMIC data already loaded)

### Quick Start

1. **Create .env file**:
   ```bash
   cp .env.example .env
   # Edit .env with your PostgreSQL connection details
   ```

2. **Configure .env**:
   ```bash
   # Example for external PostgreSQL
   POSTGRES_HOST=postgres.example.com
   POSTGRES_PORT=5432
   POSTGRES_DB=mimic
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_password
   POSTGRES_SCHEMA=public
   ```

3. **Start Streamlit service**:
   ```bash
   docker-compose up
   ```

   App accessible at `http://localhost:8501`

4. **Stop service**:
   ```bash
   docker-compose down
   ```

### View Logs

```bash
docker-compose logs -f streamlit
```

## Usage

1. **Open Dashboard**: Navigate to `http://localhost:8501`
2. **Search Patient**: Enter patient identifier (e.g., "PT001") in search field
3. **View Results**: 
   - Patient summary card appears with demographics
   - Counter badges show total records
   - Tables display encounters, diagnoses, procedures grouped by encounter
4. **Export Data**: Click "Exportar CSV" button to download table as CSV
5. **New Search**: Click "Nova Busca" to search for different patient

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_config.py
pytest tests/test_queries.py
pytest tests/test_repository.py
pytest tests/test_ui.py
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html
```

Coverage report generated in `htmlcov/index.html`

## Configuration

### Environment Variables

Create `.env` file with:

```bash
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=mimic
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_SCHEMA=public
```

**Required variables**: POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

Missing variables will cause startup error with clear message listing what's missing.

## Database

**Tables accessed** (read-only):
- `pacientes`: Patient demographics
- `encontros`: Clinical encounters/visits
- `condicoes`: Diagnoses/conditions
- `procedimentos`: Procedures

**Query type**: SELECT only (parameterized with %s placeholders)

**Connection**: External PostgreSQL managed separately from application

## Security

✅ **Implemented Protections**:
- All credentials via `.env` (excluded from git)
- No credentials in code, logs, or error messages
- Parameterized queries (SQL injection prevention)
- No PII in application logs
- Read-only database access
- User-friendly error messages (no technical details)

## Troubleshooting

### "Module not found"

```bash
pip install -r requirements.txt
```

### "Unable to connect to database"

- Check `.env` variables: `echo $POSTGRES_HOST`
- Test connection: `psql -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB`
- Verify PostgreSQL is running

### "Patient not found"

- Check spelling (exact match required, case-sensitive)
- Query database: `SELECT identificador FROM pacientes LIMIT 5`

### Port 8501 already in use

```bash
# Change port in docker-compose.yml
ports:
  - "8502:8501"
```

## Development Workflow

1. **Create feature branch**: `git checkout -b feature/your-feature`
2. **Write tests first** (in `tests/`)
3. **Implement feature** (in `src/`)
4. **Run tests**: `pytest`
5. **Test locally**: `streamlit run app.py`
6. **Commit**: `git commit -m "feat: your feature"`
7. **Push**: `git push origin feature/your-feature`
8. **Create PR**: Push and create pull request

## Code Organization

**src/config.py**: Load and validate environment variables
**src/db.py**: PostgreSQL connection management
**src/queries.py**: SQL query definitions (all SELECT, parameterized)
**src/repository.py**: Data access layer returning pandas DataFrames
**src/ui.py**: Streamlit UI components and layouts

## Performance

- Patient search: <30 seconds
- Medical history display: <3 seconds
- CSV export: <2 seconds

## Documentation

- **spec.md**: Full feature specification
- **plan.md**: Implementation plan and architecture
- **data-model.md**: Data entities and relationships
- **quickstart.md**: Detailed setup and testing

## License

[Your License Here]

## Support

For issues, questions, or contributions:
- Create an issue in the repository
- Contact the development team
- Check the documentation in `/specs/001-clinical-dashboard/`

---

**Last Updated**: 2026-05-29
**Version**: 1.0.0
**Status**: Development
