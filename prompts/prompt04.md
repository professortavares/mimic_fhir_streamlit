/speckit.plan

Plano técnico para implementar o dashboard clínico.

Stack:
- Python 3.12
- Streamlit
- PostgreSQL
- psycopg 3 ou SQLAlchemy Core
- pandas
- python-dotenv
- PyYAML para leitura opcional do dicionário
- pytest para testes básicos
- Docker e Docker Compose

Arquitetura:
- app.py: entrada Streamlit.
- src/config.py: leitura e validação de variáveis de ambiente.
- src/db.py: criação de conexão com PostgreSQL.
- src/queries.py: queries SQL parametrizadas e somente leitura.
- src/repository.py: funções de acesso a dados, retornando pandas DataFrames.
- src/ui.py: componentes de interface.
- docs/dicionario_dados.yaml: dicionário de dados.
- tests/: testes básicos sem depender de banco real.

Variáveis de ambiente:
- POSTGRES_HOST
- POSTGRES_PORT
- POSTGRES_DB
- POSTGRES_USER
- POSTGRES_PASSWORD
- POSTGRES_SCHEMA

Consultas:
1. Buscar paciente:
   SELECT * FROM {schema}.pacientes WHERE identificador = %s

2. Buscar encontros:
   SELECT * FROM {schema}.encontros WHERE paciente_id = %s ORDER BY periodo_inicio DESC NULLS LAST

3. Buscar condições:
   SELECT * FROM {schema}.condicoes WHERE paciente_id = %s ORDER BY encontro_id, code_display

4. Buscar procedimentos:
   SELECT * FROM {schema}.procedimentos WHERE paciente_id = %s ORDER BY performed_date_time DESC NULLS LAST

Regras de segurança:
- O schema pode vir do .env, mas deve ser validado contra padrão seguro de identificador SQL.
- Valores de usuário devem ser sempre parâmetros.
- O identificador do paciente nunca deve ser interpolado em SQL.
- A aplicação não deve executar INSERT, UPDATE, DELETE, DROP ou ALTER.

Interface:
- Título: Dashboard do Paciente.
- Campo de texto: Identificador do paciente.
- Botão: Buscar.
- Seções:
  1. Resumo do paciente.
  2. Indicadores: encontros, diagnósticos, procedimentos.
  3. Tabela de encontros.
  4. Tabela de diagnósticos.
  5. Tabela de procedimentos.
- Usar st.dataframe para tabelas.
- Usar st.download_button para CSV quando houver dados.

Docker:
- Dockerfile com Python 3.12 slim.
- requirements.txt.
- docker-compose.yml expondo porta 8501.
- Carregar .env no docker-compose.
- Comando: streamlit run app.py --server.address=0.0.0.0 --server.port=8501

Testes:
- Testar validação de variáveis obrigatórias.
- Testar validação segura do schema.
- Testar que queries usam placeholders.
- Testar comportamento de paciente não encontrado usando mocks.