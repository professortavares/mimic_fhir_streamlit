# Implementation Plan: Clinical Patient Dashboard

**Branch**: `001-clinical-dashboard` | **Date**: 2026-05-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-clinical-dashboard/spec.md`

## Summary

Build a read-only Streamlit web dashboard for clinical staff to search and view patient information (demographics, encounters, diagnoses, procedures) from an existing PostgreSQL database. Stack: Python 3.12, Streamlit, psycopg3, pandas. Deployment via Docker Compose. All database queries use parameterized statements; no credentials in code; all PII protected from logs.

## Technical Context

**Language/Version**: Python 3.12 with Streamlit web framework

**Primary Dependencies**: 
- Streamlit (web UI framework)
- psycopg[binary] 3.x (PostgreSQL driver, async-capable)
- pandas (data manipulation and CSV export)
- python-dotenv (environment variable management)
- PyYAML (optional: data dictionary parsing)
- pytest (unit testing)

**Storage**: PostgreSQL 12+ (existing, external, managed separately)

**Testing**: pytest with mocking/fixtures (no live database required for unit tests)

**Target Platform**: Linux server (Docker container); browser-based UI (Chrome, Firefox, Safari, Edge)

**Project Type**: Web application (single-page Streamlit app with backend data access)

**Performance Goals**: 
- Patient search: <30 seconds to locate and display full summary
- Medical history display: <3 seconds after patient found
- CSV export: <2 seconds for typical patient data volumes

**Constraints**: 
- Read-only database access (no INSERT/UPDATE/DELETE/DROP/ALTER)
- No schema migrations
- Schema name must be validated against SQL identifier pattern
- Credentials never in code, logs, or UI
- No PII in application logs

**Scale/Scope**: 
- Single patient at a time (no bulk operations, no comparisons)
- Typical patient: <100 encounters, <500 diagnoses, <500 procedures
- Single-user focus (no concurrent data conflict handling needed)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution reference**: [Constitution](../../.specify/memory/constitution.md)

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| **I. Security & Privacy** | Credentials in .env only; no PII in logs; parameterized queries | ✅ PASS | All credentials via env vars; config validation required; logging rules in place |
| **II. Database** | Read-only, parameterized queries, no schema management | ✅ PASS | All queries use %s placeholders; SELECT only; external database assumed |
| **III. Data Source of Truth** | Reference docs/dicionario_dados.yaml; use foreign keys correctly | ✅ PASS | Data dictionary loaded in config; schema/table names from .env |
| **IV. Product** | Single search field, 4 core views, clinical language | ✅ PASS | UI design aligns: search → summary + encounters + diagnoses + procedures |
| **V. Quality** | Separation of concerns, error handling, README, tests without DB | ✅ PASS | Architecture: config/db/queries/repository/ui; pytest with mocks |
| **VI. Execution** | Docker Compose, port 8501, env vars, no manual config | ✅ PASS | Dockerfile, docker-compose.yml, requirements.txt planned |

**Gate Result**: ✅ PASS — All constitution principles can be satisfied by planned architecture.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
.
├── app.py                          # Streamlit entry point
├── src/
│   ├── __init__.py
│   ├── config.py                   # Environment variable validation
│   ├── db.py                       # PostgreSQL connection management
│   ├── queries.py                  # SQL query definitions (parameterized)
│   ├── repository.py               # Data access layer (returns pandas DataFrames)
│   └── ui.py                       # Streamlit UI components
├── docs/
│   └── dicionario_dados.yaml       # Data dictionary (source of truth)
├── tests/
│   ├── __init__.py
│   ├── test_config.py              # Config validation tests
│   ├── test_queries.py             # Query parameterization tests
│   ├── test_repository.py          # Data access layer tests (mocked DB)
│   └── test_ui.py                  # UI component tests
├── Dockerfile                      # Python 3.12 slim base image
├── docker-compose.yml              # Service definition (Streamlit + .env)
├── requirements.txt                # Python dependencies
├── .env.example                    # Template for required env vars
├── .gitignore                      # Exclude .env, __pycache__, etc.
├── README.md                       # Project overview, setup instructions
└── .specify/
    └── feature.json                # Feature directory reference
```

**Structure Decision**: Single Python project (monolithic app) is appropriate for this scope. Clear separation into config/db/queries/repository/ui follows the constitution's quality principle. Tests isolated from database via mocking.

## Complexity Tracking

No constitution violations. Architecture is straightforward and aligns with all principles.

| Area | Justification | Trade-offs Considered |
|------|---------------|----------------------|
| Single Streamlit app | Scope is limited (one feature); deployment simplicity | Considered: FastAPI backend + React frontend (overkill; increases complexity) |
| Parameterized queries in code | Direct SQL with %s placeholders is simpler than ORM | Considered: SQLAlchemy Core (additional abstraction; not needed for read-only) |
| pandas DataFrames | Direct CSV export, familiar data manipulation | Considered: Custom serialization (more code; pandas is standard in data apps) |

## Phase 0: Research Tasks

*Input*: Technical context (above) — all fields populated; no NEEDS CLARIFICATION markers.

*Actions*: No research needed; all technical decisions provided by user. Proceed to Phase 1 Design.

## Phase 1: Design & Contracts

### 1.1 Data Model (data-model.md)

Will document:
- Entity definitions (Paciente, Encontro, Condicao, Procedimento) with field names from schema
- Relationships and foreign keys
- Validation rules (e.g., identificador must match exactly)
- Type mappings (PostgreSQL → Python)

### 1.2 Interface Contracts (contracts/)

Streamlit is the only external interface. Contract documentation will cover:
- Input validation (patient identifier: type, format, encoding)
- Output data shapes (patient summary card, tables, counts)
- Error message format (Portuguese language, no SQL/credentials exposed)

### 1.3 Quickstart (quickstart.md)

Will document:
- Local development setup: `pip install -r requirements.txt`
- Environment setup: `.env` file creation with required variables
- Running app locally: `streamlit run app.py`
- Running in Docker: `docker-compose up`
- Testing: `pytest`

### 1.4 Agent Context Update (CLAUDE.md)

Will update the plan reference in `CLAUDE.md` to point to this plan file for future development context.

---

**Status**: Ready for Phase 1 design work (data-model.md, contracts/, quickstart.md generation).

**Next Step**: Execute Phase 1 design; then proceed to `/speckit-tasks` for task decomposition.
