# Quickstart: Clinical Patient Dashboard

**Purpose**: Get up and running with local development and Docker deployment.

**Sections**: Setup | Running Locally | Running in Docker | Testing | Troubleshooting

---

## Setup

### Prerequisites

- Python 3.12 or later
- PostgreSQL 12+ (existing database with clinical data)
- Docker and Docker Compose (for containerized deployment)
- Git

### 1. Clone/Navigate to Repository

```bash
cd /path/to/mimic_fhir_streamlit
```

### 2. Create Virtual Environment (Local Development)

```bash
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root by copying the template:

```bash
cp .env.example .env
```

Edit `.env` and fill in your database credentials:

```bash
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=mimic
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
POSTGRES_SCHEMA=public
```

**Security**: Never commit `.env` to version control. It is automatically added to `.gitignore`.

---

## Running Locally

### Start the Streamlit App

```bash
streamlit run app.py
```

The app will start on `http://localhost:8501` by default.

### Try It Out

1. Open browser to `http://localhost:8501`
2. Enter a patient identifier (e.g., "PT001")
3. Click "Buscar" (Search)
4. View patient summary and medical history

### Stopping the App

Press `Ctrl+C` in the terminal.

---

## Running in Docker

### Prerequisites

- Docker Engine (version 20+)
- Docker Compose (version 1.29+)

### 1. Build the Docker Image

```bash
docker-compose build
```

### 2. Start the Service

```bash
docker-compose up
```

The app will start on `http://localhost:8501`.

### Verify It's Running

```bash
curl http://localhost:8501
```

You should see the Streamlit page HTML.

### Stopping the Service

Press `Ctrl+C`, then run:

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f streamlit
```

---

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_config.py
```

### Run with Coverage Report

```bash
pytest --cov=src
```

### Test Categories

- **test_config.py**: Environment variable validation, missing vars detection
- **test_queries.py**: SQL query structure validation, placeholder verification
- **test_repository.py**: Data access layer with mocked database
- **test_ui.py**: UI component functionality (mocked Streamlit)

**Note**: Tests do not require a running PostgreSQL database; all database interactions are mocked using `unittest.mock`.

---

## File Structure

```
.
├── app.py                          # Streamlit entry point
├── src/
│   ├── __init__.py
│   ├── config.py                   # Load and validate .env
│   ├── db.py                       # PostgreSQL connection
│   ├── queries.py                  # SQL query definitions
│   ├── repository.py               # Data access (returns DataFrames)
│   └── ui.py                       # Streamlit UI components
├── docs/
│   └── dicionario_dados.yaml       # Data dictionary
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_queries.py
│   ├── test_repository.py
│   └── test_ui.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Common Tasks

### Search for a Patient

1. Open app
2. Enter patient identifier
3. Click "Buscar"
4. View summary, encounters, diagnoses, procedures

### Export Data to CSV

1. After searching for a patient
2. Click "Exportar CSV" button under desired table (Encontros, Condições, Procedimentos)
3. Browser downloads CSV file named `patient_<id>_<table_type>_<date>.csv`

### Clear Search Results

Click the "Nova Busca" (New Search) button to reset the interface.

### Check Configuration

Run a quick config check:

```bash
python -c "from src.config import load_config; cfg = load_config(); print('✓ Configuration valid')"
```

If an error appears, review your `.env` file for missing/invalid variables.

---

## Troubleshooting

### "Module not found: streamlit"

**Cause**: Dependencies not installed  
**Solution**: Run `pip install -r requirements.txt`

### "Unable to connect to the database"

**Cause**: PostgreSQL host/port/credentials wrong  
**Solution**: 
- Verify `.env` variables: `echo $POSTGRES_HOST`, `echo $POSTGRES_DB`, etc.
- Test PostgreSQL connection: `psql -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB`
- Check PostgreSQL service is running

### "Patient not found"

**Cause**: Identifier doesn't exist in database  
**Solution**: 
- Verify spelling (exact match required, case-sensitive)
- Query database directly: `SELECT * FROM public.pacientes LIMIT 5` to see available identifiers

### Docker build fails

**Cause**: Python package installation issue  
**Solution**: 
- Check internet connection
- Try: `docker-compose build --no-cache`
- Review `requirements.txt` for typos

### Port 8501 already in use

**Cause**: Another app is using port 8501  
**Solution**: 
- Kill process: `lsof -ti:8501 | xargs kill -9`
- Or change port in `docker-compose.yml`: `ports: ["8502:8501"]`

---

## Next Steps

1. **Review the code**: Start with `app.py`, then `src/` modules
2. **Read the spec**: [spec.md](spec.md) documents requirements
3. **Run tests**: `pytest` to validate setup
4. **Deploy**: Use `docker-compose up` for production-like environment
5. **Extend**: Add new features by modifying `src/queries.py` and `src/ui.py`

---

## Documentation References

- **Architecture**: [Implementation Plan](plan.md)
- **Data Model**: [data-model.md](data-model.md)
- **Requirements**: [spec.md](spec.md)
- **Constitution**: [../../.specify/memory/constitution.md](../../.specify/memory/constitution.md)

