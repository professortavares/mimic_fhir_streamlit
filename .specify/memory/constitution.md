<!-- Sync Impact Report
Version: 0.0.0 → 1.0.0 (MINOR: Initial constitution creation with 6 core principles)
- New Principle 1: Security & Privacy
- New Principle 2: Database
- New Principle 3: Data Source of Truth
- New Principle 4: Product
- New Principle 5: Quality
- New Principle 6: Execution
- New Section: Governance
Templates needing review:
  - ✅ plan-template.md (no security-specific plan sections required yet)
  - ✅ spec-template.md (no additional mandatory sections)
  - ✅ tasks-template.md (security/quality tasks should follow principles)
-->

# Clinical Dashboard Streamlit Constitution

## Core Principles

### I. Security & Privacy

Protect patient data at all levels—from code storage to runtime logs. Credentials and sensitive information must never be versioned or logged.

**Rules:**
- Never store credentials (passwords, API keys, database connection strings) in version control
- All sensitive configuration must use environment variables via `.env` file (excluded from `.gitignore`)
- Never log patient identifiable information (PII): names, record numbers, SSN, dates of birth, medical record numbers
- Display only information necessary for identification (anonymized identifier) and clinical context
- Prevent cross-patient data exposure through strict query scoping by `paciente_id`
- All errors must be user-friendly without revealing system internals or data structures

**Rationale:** HIPAA and data protection regulations require strict access controls and audit trails. Patient data breaches cause legal liability and loss of trust. Credentials in code enable lateral movement in case of repository compromise.

### II. Database

The PostgreSQL database is the sole source of truth and must remain read-only from the application. No schema migrations, no modifications—only queries.

**Rules:**
- Application is read-only: SELECT queries only, no CREATE/ALTER/DROP on tables
- PostgreSQL instance already exists; application does not bootstrap or manage the database
- All queries must use parameterized statements (prepared statements); never interpolate user input directly
- Database connection pooling recommended to limit resource consumption
- Connection errors must be caught and reported to users without exposing connection details

**Rationale:** Read-only access prevents accidental data corruption and enforces separation of concerns. Parameterized queries prevent SQL injection. External database management reduces application complexity.

### III. Data Source of Truth

All data definitions originate from a single, maintainable source. The data dictionary ensures schema consistency across documentation and queries.

**Rules:**
- `docs/dicionario_dados.yaml` is the authoritative data dictionary
- Relevant tables: `pacientes`, `encontros`, `condicoes`, `procedimentos`
- Initial patient lookup uses `pacientes.identificador`
- Foreign key relationships:
  - `pacientes.id = encontros.paciente_id`
  - `pacientes.id = condicoes.paciente_id` (optional: `condicoes.encontro_id` for encounter-scoped diagnoses)
  - `pacientes.id = procedimentos.paciente_id` (optional: `procedimentos.encontro_id` for encounter-scoped procedures)
- Query builders must reference the data dictionary for field names and types

**Rationale:** A single source of truth eliminates inconsistencies between code and documentation. Formal foreign key relationships ensure referential integrity and correct data joins.

### IV. Product

The dashboard is designed for clinical users—simple, focused, and objective. It prioritizes clarity over feature richness.

**Rules:**
- Main interface: single search field for patient identification (e.g., `pacientes.identificador`)
- Search result displays four core views: patient summary, encounters, diagnoses, procedures
- UI language and terminology aligned with clinical practice (not system/database terms)
- Navigation intuitive for non-technical users; no visible developer jargon
- Empty states and error messages guide users toward resolution (e.g., "Patient not found. Please verify the ID.")

**Rationale:** Clinical users work under time pressure. A simple, focused interface reduces cognitive load and errors. Clear language prevents misinterpretation of clinical data.

### V. Quality

Code architecture, testing, and documentation ensure maintainability and reliable operation without requiring deep system knowledge.

**Rules:**
- Code must be separated into concerns: UI (Streamlit), data access (queries), configuration (env + yaml), models/schemas
- Error handling must cover: patient not found, database unavailable, missing environment variables
- `README.md` includes: project overview, local setup, Docker Compose setup, example usage
- Tests required for: configuration loading, query generation (without a live database), error handling paths
- Test suite does not require a running PostgreSQL instance (mock/fixture approach for data access)

**Rationale:** Clear separation of concerns makes code easier to understand and modify. Comprehensive error handling prevents silent failures and improves debugging. Tests without external dependencies run fast and reliably in CI/CD.

### VI. Execution

The application runs in Docker Compose for reproducibility and ease of deployment. Container setup is the canonical deployment method.

**Rules:**
- `docker-compose.yml` defines the Streamlit service and any supporting services
- Streamlit service listens on port `8501` (standard Streamlit port)
- Container image installs dependencies via `requirements.txt` or `pyproject.toml`
- Environment variables passed to container via `.env` file or docker-compose overrides
- Local development uses the same Docker Compose setup as production (no local-only magic)

**Rationale:** Docker ensures consistent environment across development, testing, and production. Port 8501 is Streamlit's standard, reducing configuration. Dependency management via standard Python packaging tools avoids manual installation steps.

## Governance

### How Amendments Work

- Constitution supersedes all other project guidance (README, inline comments, other docs)
- Amendments must document: version bump rationale, affected principles, migration steps for ongoing work
- All PRs must verify compliance with active principles; violations block merge
- Principle enforcement is codified in test suites and CI checks where feasible

### Versioning

- **MAJOR**: Backward incompatible principle removal or redefinition (e.g., removing "read-only database" rule)
- **MINOR**: New principle or materially expanded guidance (e.g., adding a data privacy principle)
- **PATCH**: Clarifications, wording improvements, non-semantic refinements

### Compliance Review

- During code review, check: credential handling, data access patterns, test coverage, deployment configuration
- During specification, verify: no implementation leakage, security requirements explicit, data flows documented
- During planning, ensure: task decomposition respects quality/security principles, no shortcuts proposed

---

**Version**: 1.0.0 | **Ratified**: 2026-05-29 | **Last Amended**: 2026-05-29
