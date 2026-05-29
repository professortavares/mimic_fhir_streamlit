# Feature Specification: Clinical Patient Dashboard

**Feature Branch**: `001-clinical-dashboard`

**Created**: 2026-05-29

**Status**: Draft

**Input**: Build a Streamlit web system for querying clinical patient information from an existing PostgreSQL database, supporting patient lookup by identifier, retrieval of patient demographics, encounters, diagnoses, and procedures with read-only access, error handling, and Docker deployment.

## Clarifications

### Session 2026-05-29

- Q1: Patient summary fields → A: Full FHIR standard (Nome, Data Nascimento, Gênero, Raça, Estado Civil, Idioma, Organização)
- Q2: Encounter relationship for diagnoses/procedures → A: Grouped by encounter (sub-sections under each encounter)
- Q3: Date display format → A: Brazilian format (DD/MM/YYYY)
- Q4: Null value handling → A: Display "N/A" or "Não informado" for null fields
- Q5: CSV export data scope → A: Export all columns including patient identifiers (complete data set)

## User Scenarios & Testing

### User Story 1 - Search and View Patient Summary (Priority: P1)

A clinical user opens the dashboard and needs to quickly find a patient by their identifier. Upon successful lookup, the user sees a clear summary of the patient's basic information (demographics, contact information, and key identifiers).

**Why this priority**: This is the core entry point into the system. Without successful patient lookup and display, no other features provide value. Every clinical user must be able to complete this workflow.

**Independent Test**: Can be fully tested by searching for an existing patient identifier and verifying that demographic information displays correctly. Delivers immediate value: clinicians can verify they have the correct patient.

**Acceptance Scenarios**:

1. **Given** the dashboard is loaded with an empty search field, **When** user enters a valid patient identifier, **Then** system displays a patient summary card with: full name (nome_familia), date of birth (data_nascimento) in DD/MM/YYYY format, gender (genero), race (raca), marital status (estado_civil), language (idioma), and organization (organizacao_id). Missing fields display "N/A".
2. **Given** a patient has been found, **When** user updates the search field and clicks "Search Again", **Then** the display refreshes with the new patient's data.
3. **Given** user searches for a non-existent patient identifier, **When** search is submitted, **Then** system displays "Patient not found" message without exposing database details.
4. **Given** database connection fails during search, **When** user attempts to search, **Then** system displays a user-friendly error message such as "Unable to connect to database. Please try again later." without revealing connection strings or technical details.

---

### User Story 2 - View Encounters, Diagnoses, and Procedures (Priority: P1)

After finding a patient, the clinical user needs to see a complete medical history: all encounters, associated diagnoses/conditions, and procedures. This provides the clinical context needed for decision-making.

**Why this priority**: Core feature supporting clinical decision-making. Clinicians need complete historical context. Without this, the system cannot serve its primary purpose.

**Independent Test**: Can be fully tested by searching for a patient with known encounters/diagnoses/procedures and verifying that all relevant records are displayed in correct order. Delivers value: clinicians have a single source for historical clinical data.

**Acceptance Scenarios**:

1. **Given** a patient with multiple encounters has been found, **When** the encounters section is displayed, **Then** encounters are listed in a table ordered by start date (most recent first) with columns: encounter type, class, start date, end date, and status.
2. **Given** a patient with diagnoses is displayed, **When** the diagnoses section is shown, **Then** diagnoses are grouped and displayed as sub-sections under each associated encounter. Each subsection lists diagnoses with: code (code_value), display name (code_display), and code system (code_system). Diagnoses without an associated encounter are displayed in a separate "Not Associated to Encounter" section. Dates display in DD/MM/YYYY format; null fields show "N/A".
3. **Given** a patient with procedures is displayed, **When** the procedures section is shown, **Then** procedures are grouped and displayed as sub-sections under each associated encounter. Each subsection lists procedures ordered by performed date (most recent first) with columns: code (code_value), display name (code_display), status (status), and performed date (performed_date_time) in DD/MM/YYYY format. Procedures without an associated encounter are displayed in a separate "Not Associated to Encounter" section. Null fields show "N/A".
4. **Given** the patient data sections are displayed, **When** user views the dashboard, **Then** counter badges show the total number of encounters, diagnoses, and procedures.
5. **Given** a patient has no encounters, diagnoses, or procedures, **When** those sections are displayed, **Then** system shows "No records" message instead of empty tables.

---

### User Story 3 - Export Data for External Use (Priority: P2)

A clinical user may need to extract patient data for external reporting, research, or care coordination. Quick CSV export capability allows easy integration with other tools.

**Why this priority**: Enhances workflow but not critical for initial patient lookup. Supports advanced use cases (reporting, data sharing, research coordination).

**Independent Test**: Can be fully tested by searching for a patient, exporting encounters/diagnoses/procedures tables to CSV, and verifying file integrity and column completeness. Delivers value: users can integrate data with external systems without manual copying.

**Acceptance Scenarios**:

1. **Given** patient encounters are displayed, **When** user clicks the CSV export button for encounters, **Then** system downloads a CSV file with all encounter columns visible in table (including paciente_id for traceability). File includes patient identifier (paciente_id) in all exported records. Dates in CSV use DD/MM/YYYY format. Null fields in CSV display as empty cells.
2. **Given** export is initiated, **When** CSV file is generated, **Then** file naming includes patient identifier and export date (e.g., `patient_ABC123_encounters_2026-05-29.csv`). Exported files include all patient identifying information (name, ID, organization) for complete data lineage.
3. **Given** user exports diagnoses or procedures, **When** exports are generated, **Then** each table is exported to a separate CSV file with all columns (including paciente_id, encontro_id when available). Each file includes complete patient demographic information in first row or header comments for traceability.

---

### Edge Cases

- **Multiple patients with same identifier**: If the database contains multiple `pacientes` records with identical `identificador`, system MUST display error and prevent data display (see FR-017).
- **Special characters in identifier**: Patient identifier search accepts special characters (spaces, hyphens, punctuation) and passes them as-is via parameterized queries (exact match, no wildcards).
- **Null/missing demographic fields**: All null fields display as "N/A" or "Não informado" (see FR-016). Empty string vs. NULL in database are treated identically (both show "N/A").
- **Very large result sets**: Patients with hundreds of encounters/diagnoses/procedures are displayed in full (no pagination required for v1). UI responsiveness at large data volumes is acceptable if <3 seconds load time (SC-002).
- **Encounters with no diagnoses/procedures**: Encounter sub-sections appear but show "No diagnoses" or "No procedures" messages; empty sections are still displayed to indicate the absence rather than omitting them.
- **Date display edge cases**: Dates with missing time components (NULL for time fields) display as DD/MM/YYYY (date only). Dates in the future or very far in past (e.g., data entry errors) are displayed as-is without validation or correction.
- **Concurrent user searches**: Multiple users can search independently without interference. Session/state is isolated per browser session (Streamlit default). No shared global state between users.
- **Missing or incomplete .env file**: System MUST fail at startup with clear error message listing which variables are missing (see FR-011).

## Requirements

### Functional Requirements

- **FR-001**: System MUST search for patients using exact match on `pacientes.identificador` field. If multiple patients exist with the same identifier, system MUST display an error message: "Multiple records found for this identifier. Please contact system administrator." and not proceed with display.
- **FR-002**: System MUST display patient demographics in a summary card: full name (nome_familia), date of birth (data_nascimento) in DD/MM/YYYY format, gender (genero), race (raca), marital status (estado_civil), language (idioma), and organization (organizacao_id). All null/missing fields MUST display as "N/A".
- **FR-003**: System MUST retrieve and display all encounters for the found patient, ordered by start date (periodo_inicio) descending. Dates MUST be displayed in DD/MM/YYYY format. Table columns: encounter type (tipo), class (classe), start date (periodo_inicio), end date (periodo_fim), status. Null fields MUST display as "N/A".
- **FR-004**: System MUST retrieve and display all diagnoses/conditions grouped by associated encounter. Within each encounter sub-section, diagnoses MUST be listed with: code (code_value), display name (code_display), code system (code_system). Diagnoses without an associated encounter MUST appear in a separate "Not Associated to Encounter" section. Null fields MUST display as "N/A".
- **FR-005**: System MUST retrieve and display all procedures grouped by associated encounter, ordered by performed date (performed_date_time) descending within each group. Within each encounter sub-section, procedures MUST display: code (code_value), display name (code_display), status (status), performed date (performed_date_time) in DD/MM/YYYY format. Procedures without an associated encounter MUST appear in a separate "Not Associated to Encounter" section. Null fields MUST display as "N/A".
- **FR-006**: System MUST display counter badges showing total number of encounters, diagnoses, and procedures.
- **FR-007**: System MUST allow users to initiate a new search (clear current results and return to search input).
- **FR-008**: System MUST provide CSV export functionality for encounters, diagnoses, and procedures. Exported CSV files MUST include all data visible in the UI tables, including patient identifiers (pacientes.identificador, pacientes.nome_familia, pacientes.id) for complete data lineage and traceability. Dates in CSV MUST use DD/MM/YYYY format. Null fields in CSV MUST be represented as empty cells. Each export file MUST be named: `patient_<identificador>_<table_type>_<export_date>.csv` (e.g., `patient_ABC123_encounters_2026-05-29.csv`).
- **FR-009**: System MUST handle "patient not found" scenario with a clear, user-friendly message.
- **FR-010**: System MUST handle database connection errors gracefully without exposing credentials, SQL, or internal error details.
- **FR-011**: System MUST handle missing or incomplete environment variables with clear startup errors.
- **FR-012**: All database queries MUST use parameterized statements (prepared statements) to prevent SQL injection.
- **FR-013**: System MUST NOT create, alter, or delete any database tables; read-only access only.
- **FR-014**: System MUST NOT log patient PII (identifiable information); errors and logs must exclude names, identifiers, dates of birth, and medical record numbers.
- **FR-015**: Credentials (database connection strings, passwords, API keys) MUST NOT appear in code, logs, or UI error messages.
- **FR-016**: System MUST consistently display null or missing values across all tables and summaries as "N/A" or "Não informado" (Portuguese for "Not informed"). This applies to all demographic, encounter, diagnosis, and procedure fields.
- **FR-017**: System MUST handle the edge case where multiple patients share the same `pacientes.identificador` value by displaying an error: "Multiple records found for this identifier. Please contact system administrator." and preventing data display until the issue is resolved.
- **FR-018**: System MUST display specific, user-friendly error messages for the following scenarios without exposing SQL, connection strings, or stack traces:
  - Patient not found: "Paciente não encontrado. Verifique o identificador e tente novamente." (Patient not found. Please verify the identifier and try again.)
  - Database connection error: "Não foi possível conectar ao banco de dados. Tente novamente em alguns instantes." (Unable to connect to the database. Please try again in a few moments.)
  - Missing environment variables at startup: "Erro de configuração: [VARIABLE_NAME] não foi definido. Verifique o arquivo .env." (Configuration error: [VARIABLE_NAME] is not set. Check your .env file.)
  - Multiple records error: "Múltiplos registros encontrados para este identificador. Entre em contato com o administrador do sistema." (Multiple records found for this identifier. Please contact the system administrator.)
  - Timeout during search: "A busca levou muito tempo. Tente novamente ou entre em contato com o suporte." (The search took too long. Please try again or contact support.)

### Key Entities

- **Paciente (Patient)**: Represents a clinical patient with demographics (name, DOB, gender, race, marital status, language, organization). Primary lookup key: `identificador`.
- **Encontro (Encounter)**: Represents a clinical visit or hospital stay with type, class, period, status, and discharge information. Foreign key: `paciente_id`.
- **Condicao (Condition/Diagnosis)**: Represents a diagnosis or health condition with code system, code, and display name. Foreign keys: `paciente_id` and optional `encontro_id`.
- **Procedimento (Procedure)**: Represents a clinical procedure with code, display name, status, and performed date. Foreign keys: `paciente_id` and optional `encontro_id`.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Clinician can locate a patient and view all demographic information within 30 seconds of entering the patient identifier.
- **SC-002**: System displays complete medical history (all encounters, diagnoses, procedures) within 3 seconds of successful patient lookup.
- **SC-003**: System handles patient not found gracefully: user receives clear message and can immediately initiate a new search.
- **SC-004**: System remains operational during database connectivity issues: users receive helpful error messages and no system crashes.
- **SC-005**: No patient PII (name, identifier, DOB) appears in application logs or error messages.
- **SC-006**: No database credentials appear in code, UI, logs, or error messages.
- **SC-007**: Application starts successfully with `docker-compose up` without manual configuration; all required environment variables are documented.
- **SC-008**: Dashboard is accessible at `http://localhost:8501` within 30 seconds of application startup.
- **SC-009**: CSV export files can be generated in under 2 seconds for typical patient data volumes.
- **SC-010**: System supports browsing patient data for multiple consecutive searches without requiring restart.

## Assumptions

- **Data availability**: The PostgreSQL database is already running and contains FHIR-compliant clinical data in the specified schema (pacientes, encontros, condicoes, procedimentos).
- **Data dictionary**: `docs/dicionario_dados.yaml` is maintained as the source of truth for field names, types, and relationships.
- **Environment configuration**: Database connection parameters (host, port, username, password, database name) are provided via environment variables in a `.env` file excluded from version control.
- **User context**: Primary users are clinical staff (doctors, nurses, administrative staff) with basic computer literacy; no advanced technical knowledge assumed.
- **Single patient focus**: The system is designed to display one patient at a time; comparison of multiple patients is out of scope for v1.
- **Read-only intent**: The database and application are used for querying only; no clinical data entry, modification, or deletion within the application.
- **Deployment model**: Docker Compose is used for local development and deployment; Kubernetes or other orchestration is out of scope for v1.
- **Browser support**: Modern web browsers (Chrome, Firefox, Safari, Edge) with JavaScript enabled are required; IE11 support is not required.
- **Performance baseline**: Network latency between application and database is typical (<500ms); handling of extremely slow networks is not a priority.
