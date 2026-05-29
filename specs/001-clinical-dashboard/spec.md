# Feature Specification: Clinical Patient Dashboard

**Feature Branch**: `001-clinical-dashboard`

**Created**: 2026-05-29

**Status**: Draft

**Input**: Build a Streamlit web system for querying clinical patient information from an existing PostgreSQL database, supporting patient lookup by identifier, retrieval of patient demographics, encounters, diagnoses, and procedures with read-only access, error handling, and Docker deployment.

## User Scenarios & Testing

### User Story 1 - Search and View Patient Summary (Priority: P1)

A clinical user opens the dashboard and needs to quickly find a patient by their identifier. Upon successful lookup, the user sees a clear summary of the patient's basic information (demographics, contact information, and key identifiers).

**Why this priority**: This is the core entry point into the system. Without successful patient lookup and display, no other features provide value. Every clinical user must be able to complete this workflow.

**Independent Test**: Can be fully tested by searching for an existing patient identifier and verifying that demographic information displays correctly. Delivers immediate value: clinicians can verify they have the correct patient.

**Acceptance Scenarios**:

1. **Given** the dashboard is loaded with an empty search field, **When** user enters a valid patient identifier, **Then** system displays patient name, date of birth, gender, race, marital status, and language preference in a clear summary card.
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
2. **Given** a patient with diagnoses is displayed, **When** the diagnoses section is shown, **Then** diagnoses are listed with code, display name, and associated encounter (if available) in a table format.
3. **Given** a patient with procedures is displayed, **When** the procedures section is shown, **Then** procedures are listed ordered by performed date (most recent first) with columns: code, display name, status, and date.
4. **Given** the patient data sections are displayed, **When** user views the dashboard, **Then** counter badges show the total number of encounters, diagnoses, and procedures.
5. **Given** a patient has no encounters, diagnoses, or procedures, **When** those sections are displayed, **Then** system shows "No records" message instead of empty tables.

---

### User Story 3 - Export Data for External Use (Priority: P2)

A clinical user may need to extract patient data for external reporting, research, or care coordination. Quick CSV export capability allows easy integration with other tools.

**Why this priority**: Enhances workflow but not critical for initial patient lookup. Supports advanced use cases (reporting, data sharing, research coordination).

**Independent Test**: Can be fully tested by searching for a patient, exporting encounters/diagnoses/procedures tables to CSV, and verifying file integrity and column completeness. Delivers value: users can integrate data with external systems without manual copying.

**Acceptance Scenarios**:

1. **Given** patient encounters are displayed, **When** user clicks the CSV export button for encounters, **Then** system downloads a CSV file with encounter data (all columns visible in table).
2. **Given** export is initiated, **When** CSV file is generated, **Then** file naming includes patient identifier and export date (e.g., `patient_ABC123_encounters_2026-05-29.csv`).
3. **Given** user exports multiple tables, **When** exports are generated, **Then** each table is in a separate file with appropriate naming.

---

### Edge Cases

- What happens when a patient identifier contains special characters (spaces, hyphens, punctuation)?
- How does the system handle very large result sets (patients with hundreds of encounters/diagnoses/procedures)?
- What happens if the database returns null values for optional fields (e.g., marital status, language)?
- How does the system handle simultaneous user searches (concurrent requests)?
- What happens if the .env file is missing or incomplete?

## Requirements

### Functional Requirements

- **FR-001**: System MUST search for patients using exact match on `pacientes.identificador` field.
- **FR-002**: System MUST display patient demographics: full name, date of birth, gender, race, marital status, language, and organization.
- **FR-003**: System MUST retrieve and display all encounters for the found patient, ordered by start date descending.
- **FR-004**: System MUST retrieve and display all diagnoses/conditions for the found patient, with optional grouping/filtering by associated encounter.
- **FR-005**: System MUST retrieve and display all procedures for the found patient, ordered by performed date descending.
- **FR-006**: System MUST display counter badges showing total number of encounters, diagnoses, and procedures.
- **FR-007**: System MUST allow users to initiate a new search (clear current results and return to search input).
- **FR-008**: System MUST provide CSV export functionality for encounters, diagnoses, and procedures tables.
- **FR-009**: System MUST handle "patient not found" scenario with a clear, user-friendly message.
- **FR-010**: System MUST handle database connection errors gracefully without exposing credentials, SQL, or internal error details.
- **FR-011**: System MUST handle missing or incomplete environment variables with clear startup errors.
- **FR-012**: All database queries MUST use parameterized statements (prepared statements) to prevent SQL injection.
- **FR-013**: System MUST NOT create, alter, or delete any database tables; read-only access only.
- **FR-014**: System MUST NOT log patient PII (identifiable information); errors and logs must exclude names, identifiers, dates of birth, and medical record numbers.
- **FR-015**: Credentials (database connection strings, passwords, API keys) MUST NOT appear in code, logs, or UI error messages.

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
