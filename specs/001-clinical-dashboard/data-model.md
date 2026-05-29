# Data Model: Clinical Patient Dashboard

**Reference**: [Implementation Plan](plan.md) | **Updated**: 2026-05-29

## Overview

The data model reflects the existing PostgreSQL schema (managed externally). The application is read-only; no migrations or schema modifications are performed.

## Entities

### 1. Paciente (Patient)

**Primary Key**: `id` (integer)

**Lookup Key**: `identificador` (string, exact match required)

**Fields**:

| Field | Type | Required | Display Format | Validation |
|-------|------|----------|-----------------|------------|
| `id` | INTEGER | Yes | Internal ID (not shown) | N/A |
| `identificador` | VARCHAR | Yes | As-is (search input) | Exact match; case-sensitive; special chars allowed |
| `nome_familia` | VARCHAR | Yes | Full name | Display in summary card |
| `genero` | VARCHAR | No | As-is | Display "N/A" if null |
| `data_nascimento` | DATE | No | DD/MM/YYYY | Display "N/A" if null |
| `raca` | VARCHAR | No | As-is | Display "N/A" if null |
| `estado_civil` | VARCHAR | No | As-is | Display "N/A" if null |
| `idioma` | VARCHAR | No | As-is | Display "N/A" if null |
| `organizacao_id` | VARCHAR | No | As-is | Display "N/A" if null |

**Constraints**:
- `identificador` must be unique in practice (database constraint assumed); if multiple records exist with same identifier, application MUST error with "Multiple records found" message (FR-017).
- All date fields stored as DATE type; application converts to DD/MM/YYYY for display.

**Usage in Application**:
- **Search**: `SELECT * FROM {schema}.pacientes WHERE identificador = %s`
- **Returned to UI**: All fields except internal system fields (if any)

---

### 2. Encontro (Encounter)

**Primary Key**: `id` (integer)

**Foreign Key**: `paciente_id` → `pacientes.id`

**Fields**:

| Field | Type | Required | Display Format | Validation |
|-------|------|----------|-----------------|------------|
| `id` | INTEGER | Yes | Internal ID (not shown) | N/A |
| `paciente_id` | INTEGER | Yes | Foreign key (not shown) | Links to patient |
| `tipo` | VARCHAR | No | As-is | Display "N/A" if null |
| `classe` | VARCHAR | No | As-is | Display "N/A" if null |
| `periodo_inicio` | TIMESTAMP | No | DD/MM/YYYY HH:MM | Display "N/A" if null; use for sorting |
| `periodo_fim` | TIMESTAMP | No | DD/MM/YYYY HH:MM | Display "N/A" if null |
| `status` | VARCHAR | No | As-is | Display "N/A" if null |
| `hospitalizacao_code` | VARCHAR | No | As-is | Display "N/A" if null |
| `alta_code` | VARCHAR | No | As-is | Display "N/A" if null |

**Constraints**:
- Sorted by `periodo_inicio` descending (most recent first); null values last.
- One encounter can have multiple associated diagnoses/procedures (one-to-many via `condicoes.encontro_id`, `procedimentos.encontro_id`).

**Usage in Application**:
- **Retrieve**: `SELECT * FROM {schema}.encontros WHERE paciente_id = %s ORDER BY periodo_inicio DESC NULLS LAST`
- **Display**: Table with columns: tipo, classe, periodo_inicio, periodo_fim, status
- **Grouping**: Diagnoses and procedures are grouped under each encounter; encounters without any related diagnoses/procedures still appear as empty sections.

---

### 3. Condicao (Diagnosis/Condition)

**Primary Key**: `id` (integer)

**Foreign Keys**: 
- `paciente_id` → `pacientes.id`
- `encontro_id` → `encontros.id` (optional; NULL indicates diagnosis not associated to specific encounter)

**Fields**:

| Field | Type | Required | Display Format | Validation |
|-------|------|----------|-----------------|------------|
| `id` | INTEGER | Yes | Internal ID (not shown) | N/A |
| `paciente_id` | INTEGER | Yes | Foreign key (not shown) | Links to patient |
| `encontro_id` | INTEGER | No | Foreign key (not shown) | Links to encounter (if applicable) |
| `code_system` | VARCHAR | No | As-is (e.g., ICD-10, SNOMED) | Display "N/A" if null |
| `code_value` | VARCHAR | No | As-is (e.g., E11.9) | Display "N/A" if null |
| `code_display` | VARCHAR | No | As-is (e.g., "Type 2 Diabetes") | Display "N/A" if null |

**Constraints**:
- Grouped by `encontro_id`: diagnoses with same `encontro_id` appear under that encounter sub-section; diagnoses with NULL `encontro_id` appear in "Not Associated to Encounter" section.
- Sorted within groups by `code_display` alphabetically.

**Usage in Application**:
- **Retrieve**: `SELECT * FROM {schema}.condicoes WHERE paciente_id = %s ORDER BY encontro_id, code_display`
- **Display**: Grouped tables under each encounter; separate section for unassociated diagnoses
- **Columns shown**: code_value, code_display, code_system

---

### 4. Procedimento (Procedure)

**Primary Key**: `id` (integer)

**Foreign Keys**: 
- `paciente_id` → `pacientes.id`
- `encontro_id` → `encontros.id` (optional; NULL indicates procedure not associated to specific encounter)

**Fields**:

| Field | Type | Required | Display Format | Validation |
|-------|------|----------|-----------------|------------|
| `id` | INTEGER | Yes | Internal ID (not shown) | N/A |
| `paciente_id` | INTEGER | Yes | Foreign key (not shown) | Links to patient |
| `encontro_id` | INTEGER | No | Foreign key (not shown) | Links to encounter (if applicable) |
| `code_value` | VARCHAR | No | As-is (e.g., 99214) | Display "N/A" if null |
| `code_display` | VARCHAR | No | As-is (e.g., "Office Visit") | Display "N/A" if null |
| `status` | VARCHAR | No | As-is (e.g., completed, in-progress) | Display "N/A" if null |
| `performed_date_time` | TIMESTAMP | No | DD/MM/YYYY HH:MM | Display "N/A" if null; use for sorting |

**Constraints**:
- Grouped by `encontro_id`: procedures with same `encontro_id` appear under that encounter sub-section; procedures with NULL `encontro_id` appear in "Not Associated to Encounter" section.
- Sorted within groups by `performed_date_time` descending (most recent first); null values last.

**Usage in Application**:
- **Retrieve**: `SELECT * FROM {schema}.procedimentos WHERE paciente_id = %s ORDER BY performed_date_time DESC NULLS LAST`
- **Display**: Grouped tables under each encounter; separate section for unassociated procedures
- **Columns shown**: code_value, code_display, status, performed_date_time

---

## Validation Rules

### Input Validation (User-Provided)

- **Patient Identifier**:
  - Type: string
  - Format: case-sensitive, exact match required
  - No wildcards or pattern matching
  - Special characters (spaces, hyphens, punctuation) allowed
  - Passed as parameterized query value (%s placeholder)

### Database Schema Validation (Configuration-Provided)

- **Schema Name**:
  - Must match SQL identifier pattern: `[a-zA-Z_][a-zA-Z0-9_]*`
  - Validated in `config.py` before connection
  - If invalid, application fails at startup with error message

### Output Validation (Display Logic)

- **Null Handling**: All null/empty values displayed as "N/A" or "Não informado" (FR-016)
- **Date Formatting**: All date/timestamp fields displayed as DD/MM/YYYY (dates) or DD/MM/YYYY HH:MM (timestamps)
- **Empty Result Sets**: If patient has no encounters/diagnoses/procedures, display "No records" message instead of empty table
- **Data Ranges**: No validation on date values (e.g., future dates, far-past dates displayed as-is)

---

## Type Mappings (PostgreSQL → Python/Pandas)

| PostgreSQL | Python | pandas | Display |
|------------|--------|--------|---------|
| INTEGER | int | int64 | As-is |
| VARCHAR | str | object | As-is (or "N/A" if null) |
| DATE | datetime.date | object | DD/MM/YYYY |
| TIMESTAMP | datetime.datetime | object | DD/MM/YYYY HH:MM |

---

## Relationships & Referential Integrity

```
Paciente (1) ──→ (N) Encontro
   ├──→ (N) Condicao
   └──→ (N) Procedimento

Encontro (1) ──→ (N) Condicao (via encontro_id, optional)
Encontro (1) ──→ (N) Procedimento (via encontro_id, optional)
```

**Assumptions**:
- All foreign key relationships exist and are maintained by external database administration
- `pacientes.id` is unique and used as join key
- `pacientes.identificador` is expected to be unique in practice (if duplicates exist, application errors)
- Referential integrity is enforced by database (no orphaned records expected)

---

## Data Dictionary Reference

All field names and types are sourced from `docs/dicionario_dados.yaml`, which serves as the authoritative reference (Principle III: Data Source of Truth).

If schema structure differs from data dictionary, data dictionary is the source of truth for application code.

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| Read-only queries only | Constitution Principle II: Database is external, application does not manage schema |
| Parameterized queries (%s placeholders) | Security: prevent SQL injection; Constitution Principle I & II |
| Null displayed as "N/A" | User experience: clear indication of missing data; clinically standard |
| Date format DD/MM/YYYY | Clarification Q3: Brazilian format for UI; matches clinician expectations |
| Grouping diagnoses/procedures by encounter | Clarification Q2: Clinical context; helps clinicians understand associated events |
| No pagination | Scope: typical patient data volumes <100 encounters/500 diagnoses/500 procedures; single-patient view |
| Separate "Not Associated to Encounter" section | Clinical clarity: diagnoses/procedures without encounter context still visible but distinguished |
