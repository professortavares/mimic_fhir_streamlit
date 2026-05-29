/speckit.constitution

Crie a constituição do projeto para um dashboard clínico em Streamlit, usando PostgreSQL como fonte de dados e Docker para execução.

Princípios obrigatórios:

1. Segurança e privacidade:
   - Nunca versionar credenciais.
   - Usar variáveis de ambiente via arquivo .env.
   - Não registrar dados sensíveis de pacientes em logs.
   - Exibir apenas informações necessárias para identificação e contexto clínico.
   - Evitar exposição de dados de outros pacientes.

2. Banco de dados:
   - O PostgreSQL já existe.
   - A aplicação não deve criar, alterar ou deletar tabelas.
   - A aplicação será somente leitura.
   - Todas as consultas devem usar parâmetros, nunca interpolação direta de strings.

3. Fonte de verdade dos dados:
   - O arquivo docs/dicionario_dados.yaml é o dicionário de dados.
   - As tabelas relevantes são pacientes, encontros, condicoes e procedimentos.
   - A busca inicial usa pacientes.identificador.
   - Os relacionamentos usam pacientes.id = encontros.paciente_id, condicoes.paciente_id e procedimentos.paciente_id.
   - Quando aplicável, condicoes.encontro_id e procedimentos.encontro_id podem ser usados para associar diagnósticos e procedimentos a encontros.

4. Produto:
   - O sistema deve ser simples, clínico e objetivo.
   - A tela principal deve permitir digitar a identificação do paciente.
   - Após a busca, deve mostrar dados do paciente, encontros, diagnósticos e procedimentos.
   - A interface deve ser clara para usuários não técnicos.

5. Qualidade:
   - Separar código de interface, acesso a dados, configuração e modelos/queries.
   - Incluir tratamento de erros para paciente não encontrado, banco indisponível e variáveis ausentes.
   - Incluir README com instruções de execução local e via Docker.
   - Incluir testes básicos para configuração e geração de queries, sem exigir banco real.

6. Execução:
   - O app deve rodar com Docker Compose.
   - O serviço Streamlit deve expor a porta 8501.
   - A imagem deve instalar dependências via requirements.txt ou pyproject.toml.