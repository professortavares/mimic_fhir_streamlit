# Task Decomposition: Clinical Patient Dashboard

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) | **Data Model**: [data-model.md](data-model.md)

**Branch**: `001-clinical-dashboard` | **Date**: 2026-05-29

---

## Overview

This task list decomposes the Clinical Patient Dashboard feature into independently testable user story phases. Each user story can be implemented and validated separately; later stories depend only on foundational infrastructure (Phase 2).

**Total Tasks**: 28 | **Estimated Duration**: 40-50 hours (full implementation)

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 (US1: Patient Search & Summary)

---

## User Story Mapping & Dependencies

```
Phase 1: Setup (Project Initialization)
    ↓
Phase 2: Foundational (Blocking Prerequisites)
    ├─→ Phase 3: US1 - Search & View Patient Summary (P1) ✓ MVP endpoint
    ├─→ Phase 4: US2 - View Medical History (P1) [depends on US1]
    └─→ Phase 5: US3 - Export Data (P2) [depends on US1]
    ↓
Phase 6: Polish & Quality
```

**Parallel Execution**:
- US1 and US2 can be developed in parallel after Phase 2 (shared data layer)
- US3 depends only on US1 (patient search) and US2 (tables)
- Tests can run in parallel after their respective implementation tasks

---

## Phase 1: Project Setup

**Goal**: Initialize project structure, configure dependencies, prepare for development.

**Duration**: 2-3 hours | **Completion Test**: Project builds, tests run, development environment ready.

### Infrastructure Tasks

- [ ] T001 Create project directory structure (app.py, src/, tests/, docs/, .specify/)
- [ ] T002 Initialize Git repository with .gitignore (*.pyc, __pycache__/, .env, .venv, .pytest_cache/)
- [ ] T003 Create requirements.txt with dependencies (streamlit, psycopg[binary], pandas, python-dotenv, pyyaml, pytest)
- [ ] T004 Create Dockerfile (Python 3.12 slim, install requirements.txt, set ENTRYPOINT streamlit run app.py)
- [ ] T005 Create docker-compose.yml (Streamlit service on port 8501, .env file loading)
- [ ] T006 Create .env.example with required variables (POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_SCHEMA)
- [ ] T007 Create README.md with project overview, setup instructions, local + Docker deployment, troubleshooting

### Documentation Tasks

- [ ] T008 Create .specify/feature.json with feature directory reference
- [ ] T009 Review and validate spec.md, plan.md, data-model.md for completeness

---

## Phase 2: Foundational Infrastructure

**Goal**: Build reusable layers (config, database, queries, repository) that all user stories depend on.

**Duration**: 8-10 hours | **Completion Test**: All modules load without errors, mocked tests pass, queries verified for parameterization.

**Note**: All tasks in this phase can run in parallel after T001-T003 complete.

### Configuration & Validation (T010-T014)

- [ ] [P] T010 Implement config.py module (load .env, validate required variables, fail at startup if missing)
- [ ] [P] T011 Implement config validation tests in tests/test_config.py (missing vars, invalid schema names)
- [ ] [P] T012 Create .env file from .env.example with test database credentials
- [ ] [P] T013 Validate schema name pattern in config.py (SQL identifier validation: [a-zA-Z_][a-zA-Z0-9_]*)
- [ ] [P] T014 Test config.py with mocked environment variables in tests/test_config.py

### Database Connection (T015-T017)

- [ ] [P] T015 Implement db.py module (PostgreSQL connection management using psycopg3)
- [ ] [P] T016 Add connection error handling with user-friendly messages in db.py
- [ ] [P] T017 Create mocks for database connection in tests/test_repository.py (fixture-based)

### SQL Queries (T018-T023)

- [ ] [P] T018 Implement queries.py module with 4 base SQL query definitions (all SELECT-only, parameterized with %s)
  - Query 1: Search patient by identificador
  - Query 2: Get encounters by paciente_id (ORDER BY periodo_inicio DESC NULLS LAST)
  - Query 3: Get conditions by paciente_id (ORDER BY encontro_id, code_display)
  - Query 4: Get procedures by paciente_id (ORDER BY performed_date_time DESC NULLS LAST)
- [ ] [P] T019 Verify all queries in queries.py use %s placeholders (no f-strings, no format())
- [ ] [P] T020 Add validation to prevent SQL injection (schema name check in queries)
- [ ] [P] T021 Create tests in tests/test_queries.py to verify placeholder usage
- [ ] [P] T022 Test all 4 queries with mock data to verify correctness
- [ ] [P] T023 Add query documentation in queries.py (which fields returned, sort order, filtering logic)

### Data Repository Layer (T024-T027)

- [ ] [P] T024 Implement repository.py module (data access functions returning pandas DataFrames)
  - get_patient(identificador) → DataFrame or None
  - get_encounters(paciente_id) → DataFrame
  - get_conditions(paciente_id) → DataFrame
  - get_procedures(paciente_id) → DataFrame
- [ ] [P] T025 Implement null-to-"N/A" conversion in repository.py (FR-016)
- [ ] [P] T026 Implement date formatting (DD/MM/YYYY) in repository.py (FR-016, Clarification Q3)
- [ ] [P] T027 Create tests in tests/test_repository.py with mocked database (pytest fixtures, no real DB)

### Basic UI Structure (T028)

- [ ] [P] T028 Implement ui.py module with helper functions (patient summary card, table display, error messages in Portuguese)

---

## Phase 3: User Story 1 - Search & View Patient Summary (P1)

**Goal**: Implement patient search and demographic summary display (core MVP feature).

**Duration**: 8-10 hours | **Completion Test**: Search for existing patient → summary card displays 7 fields in DD/MM/YYYY format; search for non-existent patient → error message; database error → friendly message.

**Independent Test**: T040 below is the acceptance test for this story.

### Application Entry Point (T029)

- [ ] T029 [US1] Implement app.py main Streamlit application structure (title, search input, search button, results area, new search button)

### Patient Search & Validation (T030-T032)

- [ ] T030 [US1] Implement patient search logic in app.py (call repository.get_patient, handle None/multiple results)
- [ ] T031 [US1] Implement error handling for patient not found (display FR-018 message: "Paciente não encontrado...")
- [ ] T032 [US1] Implement error handling for database connection failures (display FR-010/FR-018 message: "Não foi possível conectar...")

### Patient Summary Display (T033-T036)

- [ ] T033 [US1] Implement patient summary card display in ui.py (7 fields: nome_familia, data_nascimento, genero, raca, estado_civil, idioma, organizacao_id)
- [ ] T034 [US1] Apply formatting to summary card (dates as DD/MM/YYYY, nulls as "N/A")
- [ ] T035 [US1] Implement "New Search" button to clear results and reset app state
- [ ] T036 [US1] Test summary card with mocked patient data (various null/non-null combinations) in tests/test_ui.py

### US1 Acceptance Testing (T037-T040)

- [ ] T037 [US1] Create integration test for US1: search existing patient → summary displays correctly (tests/test_us1_integration.py)
- [ ] T038 [US1] Create integration test for US1: search non-existent patient → error message
- [ ] T039 [US1] Create integration test for US1: database error scenario → friendly message
- [ ] T040 [US1] Manual acceptance test: Verify SA1-SA4 scenarios from spec.md (acceptance scenarios for US1)

---

## Phase 4: User Story 2 - View Medical History (P1)

**Goal**: Display encounters, diagnoses, and procedures grouped by encounter (core clinical data).

**Duration**: 12-15 hours | **Completion Test**: Search patient → encounters table, diagnoses grouped by encounter, procedures grouped by encounter, counter badges, empty states displayed.

**Dependencies**: Requires US1 (patient search) to be complete.

**Independent Test**: T062 below is the acceptance test for this story.

### Counter Badges (T041-T042)

- [ ] T041 [US2] Implement counter badges in ui.py (encounters, diagnoses, procedures counts)
- [ ] T042 [US2] Display counter badges below patient summary (using st.metric or st.columns)

### Encounters Table (T043-T045)

- [ ] T043 [US2] Implement encounters table display in ui.py (columns: tipo, classe, periodo_inicio, periodo_fim, status)
- [ ] T044 [US2] Apply formatting to encounters table (dates as DD/MM/YYYY, nulls as "N/A")
- [ ] T045 [US2] Implement "No records" empty state for patients without encounters

### Diagnoses by Encounter (T046-T050)

- [ ] T046 [US2] Implement grouping logic in repository.py (group conditions by encontro_id)
- [ ] T047 [US2] Implement diagnoses display in ui.py (sub-sections by encounter, "Not Associated to Encounter" section)
- [ ] T048 [US2] Display diagnoses table columns (code_value, code_display, code_system)
- [ ] T049 [US2] Apply formatting to diagnoses table (nulls as "N/A")
- [ ] T050 [US2] Implement "No records" empty state for patients without diagnoses

### Procedures by Encounter (T051-T055)

- [ ] T051 [US2] Implement grouping logic in repository.py (group procedures by encontro_id)
- [ ] T052 [US2] Implement procedures display in ui.py (sub-sections by encounter, "Not Associated to Encounter" section, sorted by performed_date_time DESC)
- [ ] T053 [US2] Display procedures table columns (code_value, code_display, status, performed_date_time)
- [ ] T054 [US2] Apply formatting to procedures table (dates as DD/MM/YYYY, nulls as "N/A")
- [ ] T055 [US2] Implement "No records" empty state for patients without procedures

### US2 Acceptance Testing (T056-T062)

- [ ] [P] T056 [US2] Create unit tests for encounter grouping logic in tests/test_repository.py
- [ ] [P] T057 [US2] Create unit tests for condition grouping logic in tests/test_repository.py
- [ ] [P] T058 [US2] Create unit tests for procedure grouping and sorting in tests/test_repository.py
- [ ] T059 [US2] Create integration test for US2: search patient with encounters → all data displays grouped by encounter (tests/test_us2_integration.py)
- [ ] T060 [US2] Create integration test for US2: patient without diagnoses → "No diagnoses" message shown
- [ ] T061 [US2] Create integration test for US2: patient without procedures → "No procedures" message shown
- [ ] T062 [US2] Manual acceptance test: Verify SA1-SA5 scenarios from spec.md (acceptance scenarios for US2)

---

## Phase 5: User Story 3 - Export Data (P2)

**Goal**: Provide CSV export buttons for clinical data tables (optional but valuable feature).

**Duration**: 5-6 hours | **Completion Test**: Click export button → CSV downloads with correct filename, all columns, date format DD/MM/YYYY, patient identifiers included (FR-008).

**Dependencies**: Requires US1 and US2 (patient search and tables).

**Independent Test**: T075 below is the acceptance test for this story.

### CSV Export Infrastructure (T063-T066)

- [ ] T063 [US3] Implement CSV export function in repository.py (convert DataFrame to CSV with patient identifier in filename)
- [ ] T064 [US3] Apply formatting to CSV exports (dates as DD/MM/YYYY, nulls as empty cells, include patient identifiers per FR-008)
- [ ] T065 [US3] Create filename template for exports: `patient_{identificador}_{table_type}_{export_date}.csv`
- [ ] T066 [US3] Test CSV generation logic with mocked data in tests/test_repository.py

### Export Buttons in UI (T067-T070)

- [ ] T067 [US3] Implement CSV export button for encounters table in ui.py (using st.download_button)
- [ ] T068 [US3] Implement CSV export button for diagnoses table in ui.py
- [ ] T069 [US3] Implement CSV export button for procedures table in ui.py
- [ ] T070 [US3] Test export buttons with mock data (verify filenames, content, formatting)

### US3 Acceptance Testing (T071-T075)

- [ ] T071 [US3] Create test for CSV encounters export in tests/test_us3_integration.py
- [ ] T072 [US3] Create test for CSV diagnoses export (verify grouping preserved in CSV)
- [ ] T073 [US3] Create test for CSV procedures export (verify date sorting preserved)
- [ ] T074 [US3] Verify CSV contents include patient identifiers (FR-008) and dates are DD/MM/YYYY
- [ ] T075 [US3] Manual acceptance test: Verify SA1-SA3 scenarios from spec.md (acceptance scenarios for US3)

---

## Phase 6: Polish & Quality

**Goal**: Finalize documentation, run full test suite, verify constitution compliance, prepare for deployment.

**Duration**: 5-7 hours | **Completion Test**: All tests pass (100%), application runs in Docker without errors, documentation complete, no PII in logs.

### Logging & Security (T076-T079)

- [ ] T076 Implement logging configuration in config.py (logs to file, no PII per FR-014)
- [ ] T077 Verify no credentials logged (grep -r "POSTGRES" src/ should return no matches in log output)
- [ ] T078 Verify no patient PII in error messages (verify all error messages use FR-018 templates)
- [ ] T079 Test that .env file is excluded from Git (.gitignore verified)

### Documentation & README (T080-T083)

- [ ] T080 Finalize README.md with all setup instructions, local and Docker examples
- [ ] T081 Add API documentation to README.md (list all public functions in repository.py)
- [ ] T082 Create DEVELOPER.md with architecture overview, contribution guidelines
- [ ] T083 Verify all code comments are clear and match implementation (no outdated comments)

### Testing & Validation (T084-T087)

- [ ] T084 Run full test suite: `pytest` (all tests pass, >80% code coverage target)
- [ ] T085 Run application locally: `streamlit run app.py` (verify startup, test search flow manually)
- [ ] T086 Run application in Docker: `docker-compose up` (verify port 8501 accessible, test search flow)
- [ ] T087 Verify performance targets (SC-001 <30s search, SC-002 <3s history display, SC-009 <2s CSV export)

### Constitution Compliance (T088-T090)

- [ ] T088 Verify Principle I (Security & Privacy): No credentials in code, .env excluded, no PII in logs
- [ ] T089 Verify Principle II (Database): All queries SELECT-only, parameterized, no schema modifications
- [ ] T090 Verify Principle VI (Execution): Docker Compose setup works, port 8501 exposed, environment variables properly loaded

### Final Checks (T091-T094)

- [ ] T091 Code review: Check all modules for code quality, style, comments
- [ ] T092 Security review: Run basic SAST checks (no hardcoded passwords, no SQL injection risks)
- [ ] T093 Performance profiling: Verify database query performance for typical data volumes
- [ ] T094 Create DEPLOYMENT.md with production deployment checklist (environment setup, backup procedures, etc.)

---

## Task Execution Strategy

### MVP Delivery (Recommended First Release)

**Scope**: Phase 1 + Phase 2 + Phase 3 (Tasks T001-T040)

**Duration**: 18-23 hours

**Deliverable**: Fully functional patient search with summary card display, ready for clinical user testing.

**Benefits**:
- Core feature complete and testable
- Foundation in place for future enhancements
- Can be deployed and used immediately
- User feedback informs next phases (US2, US3)

**Next Phases**: After MVP validation, proceed to Phase 4 (US2) and Phase 5 (US3).

### Parallel Execution by Role

**Backend Developer**:
1. Tasks T010-T027 (config, db, queries, repository) - Foundation
2. Tasks T043-T054 (encounters, diagnoses, procedures logic) - US2
3. Tasks T063-T066 (CSV export logic) - US3

**Frontend Developer**:
1. Tasks T029-T036 (patient search & summary UI) - US1
2. Tasks T041-T070 (all UI components & export buttons) - US2 & US3

**QA/Testing**:
1. Tasks T037-T040 (US1 acceptance tests)
2. Tasks T056-T062 (US2 acceptance tests)
3. Tasks T071-T075 (US3 acceptance tests)
4. Tasks T084-T087 (final validation)

---

## Risk Mitigation

| Risk | Mitigation Task |
|------|-----------------|
| Database connectivity issues | T016, T032 (error handling + user-friendly messages) |
| SQL injection vulnerabilities | T018, T019, T021, T078 (parameterized queries, validation) |
| PII exposure in logs | T076, T077, T078 (logging config, verification) |
| Performance degradation with large datasets | T087 (performance profiling, verify SC-002) |
| Environment configuration errors | T010-T014 (validation at startup) |

---

## Success Metrics

Upon completion of all tasks:

- ✅ 100% of requirements (FR-001 to FR-018) implemented
- ✅ All 3 user stories independently testable and deployable
- ✅ All 10 success criteria (SC-001 to SC-010) met
- ✅ All acceptance scenarios pass manual testing
- ✅ Constitution compliance verified (all 6 principles)
- ✅ Zero PII or credentials in code/logs
- ✅ Docker deployment working end-to-end
- ✅ >80% code coverage via pytest
- ✅ Documentation complete and reviewed

---

## Task Tracking Template

Use this template to track progress:

```
Phase: [Phase Number/Name]
Status: [Not Started | In Progress | Complete]
Owner: [Name]
Duration: [Estimated hours]

Task | Status | Owner | Notes
T001 | ☐ | - | -
T002 | ☐ | - | -
...
```

---

## References

- **Specification**: [spec.md](spec.md) - All user stories, requirements, acceptance criteria
- **Implementation Plan**: [plan.md](plan.md) - Technical context, architecture, tech stack
- **Data Model**: [data-model.md](data-model.md) - Entity definitions, validation rules, type mappings
- **Interface Contract**: [contracts/streamlit-ui-contract.md](contracts/streamlit-ui-contract.md) - UI specs, error messages, navigation
- **Quickstart**: [quickstart.md](quickstart.md) - Local and Docker setup, testing, troubleshooting
- **Constitution**: [../../.specify/memory/constitution.md](../../.specify/memory/constitution.md) - Project principles and governance
