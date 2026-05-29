/speckit.specify

Criar um sistema web em Streamlit para consulta de informações clínicas de um paciente a partir de um banco PostgreSQL existente.

Contexto:
- Já existe um banco PostgreSQL com dados clínicos.
- O dicionário de dados está em docs/dicionario_dados.yaml.
- As credenciais estarão em um arquivo .env.
- A aplicação será executada em Docker.
- A aplicação será somente leitura.

Entrada principal:
- O usuário deve informar a identificação do paciente.
- Essa identificação corresponde ao campo pacientes.identificador.

Fluxo principal:
1. Usuário abre o dashboard.
2. Usuário informa o identificador do paciente.
3. Sistema busca o paciente na tabela pacientes.
4. Se encontrado, o sistema exibe:
   - resumo do paciente;
   - encontros do paciente;
   - diagnósticos/condições do paciente;
   - procedimentos do paciente.
5. Se não encontrado, exibe mensagem clara.
6. Se houver erro de conexão, exibe mensagem amigável sem vazar credenciais ou SQL sensível.

Dados do paciente:
- pacientes.id
- pacientes.nome_familia
- pacientes.genero
- pacientes.data_nascimento
- pacientes.raca
- pacientes.identificador
- pacientes.idioma
- pacientes.estado_civil
- pacientes.organizacao_id

Encontros:
- encontros.id
- encontros.tipo
- encontros.classe
- encontros.periodo_inicio
- encontros.periodo_fim
- encontros.status
- encontros.hospitalizacao_code
- encontros.alta_code
- encontros.paciente_id

Diagnósticos/condições:
- condicoes.id
- condicoes.code_system
- condicoes.code_value
- condicoes.code_display
- condicoes.paciente_id
- condicoes.encontro_id

Procedimentos:
- procedimentos.id
- procedimentos.code_value
- procedimentos.code_display
- procedimentos.status
- procedimentos.performed_date_time
- procedimentos.paciente_id
- procedimentos.encontro_id

Requisitos funcionais:
- Buscar paciente por identificador exato.
- Exibir dados do paciente em cards ou seção resumida.
- Exibir encontros em tabela ordenada por periodo_inicio descendente.
- Exibir diagnósticos em tabela, preferencialmente agrupáveis por encontro.
- Exibir procedimentos em tabela, ordenados por performed_date_time descendente.
- Permitir recarregar a busca.
- Mostrar contadores: número de encontros, diagnósticos e procedimentos.
- Permitir exportar as tabelas exibidas para CSV, se simples de implementar.

Requisitos não funcionais:
- Rodar em Docker.
- Usar Streamlit.
- Usar conexão PostgreSQL via variáveis de ambiente.
- Não armazenar credenciais no código.
- Usar queries parametrizadas.
- Ser somente leitura.
- Ter README com instruções.
- Ter estrutura de projeto organizada.

Critérios de aceitação:
- Ao informar um identificador existente, o dashboard mostra paciente, encontros, diagnósticos e procedimentos.
- Ao informar identificador inexistente, mostra "Paciente não encontrado".
- Se o banco estiver indisponível, mostra erro controlado.
- Nenhuma credencial aparece na tela ou nos logs.
- O app sobe com docker compose up.
- A tela fica acessível em http://localhost:8501.