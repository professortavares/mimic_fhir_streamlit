# Interface Contract: Streamlit UI

**Purpose**: Define input/output contracts for the Streamlit web interface.

**Audience**: Frontend developers, QA, users

---

## Overview

The Streamlit UI is the primary user-facing interface. This contract defines:
- Input fields and validation
- Output data shapes and formatting
- Error message formats
- Navigation flows

---

## Input Contract

### Patient Identifier Search

**Input Field**: Text input for `pacientes.identificador`

| Property | Specification |
|----------|---------------|
| **Field Type** | `st.text_input()` |
| **Label** | "Identificador do Paciente" (Portuguese) |
| **Placeholder** | "ex: PT001" |
| **Type** | String |
| **Length Limit** | No enforced limit; limited by database column size |
| **Special Characters** | Allowed (spaces, hyphens, punctuation) |
| **Case Sensitivity** | Exact match required; case-sensitive |
| **Validation Timing** | On button click ("Buscar"), not real-time |
| **Error Format** | See Output Contract: Error Messages |

**Usage Example**:
```python
patient_id = st.text_input("Identificador do Paciente", placeholder="ex: PT001")
if st.button("Buscar"):
    # Query database with exact match
    search_patient(patient_id)
```

---

## Output Contract

### 1. Patient Summary Card

**Condition**: Displayed after successful patient lookup

**Data Structure**:

| Field | Format | Example | Null Handling |
|-------|--------|---------|---------------|
| `nome_familia` | Text | "Silva, João" | "N/A" |
| `data_nascimento` | DD/MM/YYYY | "15/03/1965" | "N/A" |
| `genero` | Text | "M" or "F" | "N/A" |
| `raca` | Text | "Caucasiano" | "N/A" |
| `estado_civil` | Text | "Casado" | "N/A" |
| `idioma` | Text | "Português" | "N/A" |
| `organizacao_id` | Text | "Hospital Central" | "N/A" |

**Display Format** (Example):

```
┌─────────────────────────────────────┐
│ Silva, João                         │
├─────────────────────────────────────┤
│ Data Nascimento: 15/03/1965         │
│ Gênero: M                           │
│ Raça: Caucasiano                    │
│ Estado Civil: Casado                │
│ Idioma: Português                   │
│ Organização: Hospital Central       │
└─────────────────────────────────────┘
```

**Implementation**: Use `st.metric()` or `st.columns()` with `st.write()` for card-like layout.

---

### 2. Counter Badges

**Condition**: Displayed below patient summary

**Data Structure**:

| Badge | Count Source | Format | Example |
|-------|--------------|--------|---------|
| Encontros | COUNT(encontros WHERE paciente_id = patient.id) | Integer | 12 |
| Diagnósticos | COUNT(condicoes WHERE paciente_id = patient.id) | Integer | 47 |
| Procedimentos | COUNT(procedimentos WHERE paciente_id = patient.id) | Integer | 38 |

**Display Format**:

```
🏥 Encontros: 12    📋 Diagnósticos: 47    🔧 Procedimentos: 38
```

**Implementation**: Use `st.metric()` side-by-side or custom HTML with `st.markdown()`.

---

### 3. Encounters Table

**Condition**: Displayed if patient has encounters (count > 0)

**Data Structure**:

| Column | Source | Format | Null Handling |
|--------|--------|--------|---------------|
| Tipo | `encontros.tipo` | Text | "N/A" |
| Classe | `encontros.classe` | Text | "N/A" |
| Período Início | `encontros.periodo_inicio` | DD/MM/YYYY HH:MM | "N/A" |
| Período Fim | `encontros.periodo_fim` | DD/MM/YYYY HH:MM | "N/A" |
| Status | `encontros.status` | Text | "N/A" |

**Sorting**: By `periodo_inicio` descending (most recent first); null values last

**Display Format**: `st.dataframe()` with all columns visible

**Empty State**: If count = 0: "Nenhum encontro registrado"

---

### 4. Diagnoses (Conditions) by Encounter

**Condition**: Displayed if patient has diagnoses (count > 0)

**Structure**:
- **For each encounter** with diagnoses:
  - Encounter header: "Encontro: {tipo} ({periodo_inicio})"
  - Sub-table with columns:
    - Code Value: `condicoes.code_value`
    - Code Display: `condicoes.code_display`
    - Code System: `condicoes.code_system`

- **Separate section** for diagnoses without `encontro_id`:
  - Header: "Diagnósticos Não Associados a Encontro"
  - Same column structure

**Null Handling**: All null fields display "N/A"

**Display Format**: Use `st.subheader()` for encounter grouping, `st.dataframe()` for tables

**Empty State**: If count = 0: "Nenhuma diagnóstico registrado"

---

### 5. Procedures by Encounter

**Condition**: Displayed if patient has procedures (count > 0)

**Structure**:
- **For each encounter** with procedures:
  - Encounter header: "Encontro: {tipo} ({periodo_inicio})"
  - Sub-table with columns:
    - Code Value: `procedimentos.code_value`
    - Code Display: `procedimentos.code_display`
    - Status: `procedimentos.status`
    - Data Realização: `procedimentos.performed_date_time` (DD/MM/YYYY HH:MM)

- **Separate section** for procedures without `encontro_id`:
  - Header: "Procedimentos Não Associados a Encontro"
  - Same column structure

**Sorting** (within each encounter): By `performed_date_time` descending (most recent first); null last

**Null Handling**: All null fields display "N/A"

**Display Format**: Use `st.subheader()` for encounter grouping, `st.dataframe()` for tables

**Empty State**: If count = 0: "Nenhum procedimento registrado"

---

### 6. CSV Export Buttons

**Condition**: Displayed below each table if data present

**Button Format**: `st.download_button()`

**File Naming**: `patient_{identificador}_{table_type}_{export_date}.csv`

**Examples**:
- `patient_PT001_encounters_2026-05-29.csv`
- `patient_PT001_diagnoses_2026-05-29.csv`
- `patient_PT001_procedures_2026-05-29.csv`

**CSV Contents**:
- All columns visible in UI table
- Includes patient identifiers (paciente_id, patient.identificador) for traceability
- Dates in DD/MM/YYYY format
- Null values as empty cells

**Implementation**:
```python
csv_data = encounters_df.to_csv(index=False)
st.download_button(
    label="Exportar CSV",
    data=csv_data,
    file_name=f"patient_{patient_id}_encounters_{export_date}.csv",
    mime="text/csv"
)
```

---

## Error Messages

### Message Format

All error messages are displayed using `st.error()` and follow this format:

**Template**: "Mensagem amigável em português. Não revele SQL, credenciais, ou detalhes internos."

### Specific Error Scenarios

| Scenario | Message | Code |
|----------|---------|------|
| Patient not found | "Paciente não encontrado. Verifique o identificador e tente novamente." | FR-018 |
| Database connection error | "Não foi possível conectar ao banco de dados. Tente novamente em alguns instantes." | FR-018 |
| Multiple records found | "Múltiplos registros encontrados para este identificador. Entre em contato com o administrador do sistema." | FR-017 |
| Missing environment variable | "Erro de configuração: [VAR_NAME] não foi definido. Verifique o arquivo .env." | FR-011 |
| Search timeout | "A busca levou muito tempo. Tente novamente ou entre em contato com o suporte." | FR-018 |

### What NOT to Display

- ❌ SQL query text
- ❌ Database connection strings
- ❌ Password values or credential hints
- ❌ Stack traces or exception details
- ❌ Table/column names (unless necessary)
- ❌ Patient PII in error context (avoid "Patient John Smith not found")

---

## Navigation & Flow

### Initial State
```
[Search Input] [Buscar Button]
```

### After Successful Search
```
Patient Summary Card
Counter Badges
Encounters Table → [CSV Export]
Diagnoses by Encounter → [CSV Export]
Procedures by Encounter → [CSV Export]
[Nova Busca Button]
```

### After Failed Search
```
[Search Input] [Buscar Button]
❌ Error message
```

### New Search
Button "Nova Busca" clears all results and returns to initial state (empty input field).

---

## Implementation Guidelines

### Streamlit-Specific

1. **Session State**: Use `st.session_state` to maintain search history if needed (not required for v1)
2. **Caching**: Consider `@st.cache_data` for query results if user re-runs without changing input
3. **Responsive Design**: `st.columns()` for multi-column layouts; adjust for narrow screens
4. **Date Picker**: Manual text input preferred over date picker (simpler for clinical workflows)

### Internationalization

- **Language**: Portuguese (Brazil)
- **Date Format**: DD/MM/YYYY (Brazilian standard)
- **Number Format**: Use comma as decimal separator if needed (e.g., "1,5" instead of "1.5")
- **Terminology**: Match clinical/healthcare domain language (não use jargão técnico)

### Accessibility

- Use clear, large fonts for readability (especially for older clinical staff)
- High contrast between text and background
- Descriptive labels for all inputs
- Error messages visible and not dismissible until addressed

---

## Testing Acceptance Criteria

| Test | Expected Behavior |
|------|-------------------|
| Valid patient search | Patient summary + encounters + diagnoses + procedures displayed |
| Invalid patient identifier | "Patient not found" error shown; no crash |
| Special characters in identifier | Handled correctly; exact match applied |
| Patient with no encounters | Empty state "Nenhum encontro registrado" shown |
| CSV export button | Downloads file with correct name and content |
| Database offline | "Unable to connect" error shown; app remains responsive |
| Long-running search | Timeout message after 5 seconds; user can retry |

---

## Reference

- **Data Model**: [data-model.md](../data-model.md)
- **Implementation Plan**: [plan.md](../plan.md)
- **Feature Spec**: [spec.md](../spec.md)

