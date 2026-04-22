# 🤖 Text-to-SQL E-commerce Agent

Um agente inteligente que converte perguntas em linguagem natural em consultas SQL otimizadas, executadas contra um banco de dados SQLite de e-commerce. Utiliza o Google Gemini para processamento de linguagem natural e oferece múltiplas interfaces para interação.

## ✨ Características Principais

- **Conversão Natural-to-SQL**: Transforma perguntas em linguagem natural em queries SQL válidas
- **Schema Linking Automático**: Identifica automaticamente quais tabelas e colunas são relevantes
- **Recuperação Inteligente de Valores**: Enriquece o contexto com valores existentes no banco de dados
- **Guardrails de Segurança**: Valida queries para garantir que apenas operações de leitura sejam executadas
- **Geração Automática de Gráficos**: Cria visualizações automáticas dos resultados (gráficos de barras, linhas, dispersão, pizza)
- **Privacidade de Dados**: Suporta anonimização de informações sensíveis
- **Múltiplas Interfaces**:
  - CLI (Command Line Interface)
  - API REST (FastAPI)
  - Interface Web (Streamlit)

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.9+
- Chave de API do Google Gemini
- SQLite 3.x

### Instalação

1. Clone o repositório:
```bash
git clone <url-do-repositório>
cd atividade-03
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

### Configuração

1. Crie um arquivo `.env` na raiz do projeto:
```env
GOOGLE_API_KEY=sua-chave-api-do-gemini
GEMINI_MODEL=gemini-2.5-flash
SQLITE_DB_PATH=banco.db
MAX_ROWS=200
SQLITE_TIMEOUT_SECONDS=15
CANDIDATE_TEMPERATURES=0.0,0.2,0.4
MAX_CORRECTION_RETRIES=1
GEMINI_MAX_RETRIES=3
```

2. Certifique-se de que o arquivo `banco.db` está na raiz do projeto.

## 📖 Como Usar

### 1. Interface de Linha de Comando (CLI)

Execute uma pergunta simples:
```bash
python main.py --question "Quais são os 10 produtos mais vendidos?"
```

Ou:
```bash
python main.py -q "Qual é o valor total de vendas por categoria?"
```

### 2. API REST (FastAPI)

Inicie o servidor da API:
```bash
uvicorn app.api:app --reload --port 8000
```

A API estará disponível em `http://localhost:8000`

**Endpoints principais:**

- `GET /health` - Verifica o status do servidor
- `POST /query` - Executa uma pergunta

Exemplo de requisição:
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Quais são os 10 produtos mais vendidos?",
    "anonymize": false,
    "page_limit": 50,
    "page_offset": 0
  }'
```

### 3. Interface Web (Streamlit)

Inicie a aplicação Streamlit:
```bash
streamlit run streamlit_app.py
```

A interface será aberta automaticamente em `http://localhost:8501`

**Funcionalidades da interface web:**
- Campo de texto para inserir perguntas em português
- Seleção automática de tipo de gráfico
- Visualização interativa dos dados
- Opção de anonimizar dados sensíveis
- Paginação de resultados

## 📁 Estrutura do Projeto

```
atividade-03/
├── main.py                    # Ponto de entrada CLI
├── streamlit_app.py          # Interface web Streamlit
├── requirements.txt          # Dependências Python
├── pyrightconfig.json        # Configuração do Pyright (type checking)
├── banco.db                  # Banco de dados SQLite (e-commerce)
├── .env                      # Variáveis de ambiente (não incluído no git)
│
├── app/                      # Pacote principal da aplicação
│   ├── __init__.py
│   ├── api.py               # Servidor FastAPI
│   ├── cli.py               # Interface CLI e builder
│   ├── pipeline.py          # Pipeline principal Text-to-SQL
│   ├── config.py            # Gerenciamento de configurações
│   ├── gemini_client.py     # Cliente do Google Gemini
│   ├── sql_executor.py      # Executor de queries SQLite
│   ├── schema_linking.py    # Identificação de schema relevante
│   ├── value_retriever.py   # Recuperação de valores do banco
│   ├── guardrails.py        # Validação de segurança SQL
│   ├── charting.py          # Geração automática de gráficos
│   ├── formatter.py         # Formatação de respostas
│   ├── enhancements.py      # Enriquecimento de payloads
│   ├── postprocessing.py    # Pós-processamento de dados
│   ├── privacy.py           # Funcionalidades de privacidade
│   └── schema.py            # Definições de schema
│
├── tests/                   # Testes unitários
│   ├── conftest.py
│   ├── test_charting.py
│   ├── test_executor.py
│   ├── test_guardrails.py
│   ├── test_pipeline_vote.py
│   ├── test_postprocessing.py
│   ├── test_privacy.py
│   └── test_schema_linking.py
│
├── eval/                    # Avaliação e análise
│   └── evaluation_questions.json
│
├── notebooks/               # Jupyter notebooks (experimental)
│
├── scripts/                 # Scripts utilitários
│   └── run_eval.py
│
└── README.md               # Este arquivo
```

## 🔧 Componentes Principais

### Pipeline Text-to-SQL (`app/pipeline.py`)

O coração da aplicação. Coordena todo o fluxo de processamento:
1. Schema Linking - identifica quais tabelas usar
2. Value Retrieval - obtém valores de exemplo
3. Geração de SQL - cria múltiplos candidatos de SQL
4. Validação - verifica segurança com guardrails
5. Execução - executa a query validada
6. Pós-processamento - formata e enriquece resultados

### Schema Linking (`app/schema_linking.py`)

Identifica automaticamente quais tabelas e colunas do banco de dados são relevantes para a pergunta do usuário.

### Guardrails (`app/guardrails.py`)

Implementa mecanismos de segurança para garantir que:
- Apenas queries de **leitura** (SELECT) sejam executadas
- Não haja acesso a operações perigosas (DROP, DELETE, UPDATE, INSERT)
- As queries sejam seguras para execução

### Geração de Gráficos (`app/charting.py`)

Seleciona automaticamente o tipo de gráfico mais apropriado baseado nos dados:
- Gráfico de barras (valores categóricos)
- Gráfico de linhas (séries temporais)
- Gráfico de dispersão (correlação)
- Gráfico de pizza (proporções)

### Privacidade (`app/privacy.py`)

Oferece funcionalidades para anonimizar dados sensíveis quando necessário.

## 🧪 Testes

Execute os testes com pytest:
```bash
pytest tests/ -v
```

Ou execute testes de um módulo específico:
```bash
pytest tests/test_pipeline_vote.py -v
```

**Cobertura de testes:**
- Testes de schema linking
- Testes de execução de queries
- Testes de guardrails de segurança
- Testes de charting automático
- Testes de postprocessing
- Testes de privacidade

## 🌍 Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `GOOGLE_API_KEY` | - | Chave de API do Google Gemini (obrigatória) |
| `GEMINI_API_KEY` | - | Alias para GOOGLE_API_KEY |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Modelo Gemini a usar |
| `SQLITE_DB_PATH` | `banco.db` | Caminho para o banco SQLite |
| `MAX_ROWS` | `200` | Número máximo de linhas retornadas |
| `SQLITE_TIMEOUT_SECONDS` | `15` | Timeout para execução de queries |
| `CANDIDATE_TEMPERATURES` | `0.0,0.2,0.4` | Temperaturas para geração de SQL candidates |
| `MAX_CORRECTION_RETRIES` | `1` | Número máximo de tentativas de correção |
| `GEMINI_MAX_RETRIES` | `3` | Número máximo de tentativas da API Gemini |

## 📚 Dependências Principais

- **google-genai**: Cliente oficial do Google Gemini
- **fastapi**: Framework web moderno para APIs
- **streamlit**: Framework para interfaces web de dados
- **pandas**: Manipulação e análise de dados
- **plotly**: Visualização interativa de dados
- **pytest**: Framework de testes
- **python-dotenv**: Gerenciamento de variáveis de ambiente

## 🐛 Troubleshooting

### Erro: "GOOGLE_API_KEY não definida"
Certifique-se de que o arquivo `.env` existe na raiz do projeto e contém a chave:
```env
GOOGLE_API_KEY=sua-chave-aqui
```

### Erro: "Banco de dados não encontrado"
Verifique se o arquivo `banco.db` existe no caminho especificado em `SQLITE_DB_PATH`.

### Query timeout
Se você receber erros de timeout, aumente o valor de `SQLITE_TIMEOUT_SECONDS` no arquivo `.env`.

### Falha na API Gemini
A aplicação implementa retry automático com backoff exponencial. Se persistir:
- Verifique sua chave de API
- Verifique a cota de requisições
- Tente novamente em alguns minutos

## 💡 Exemplos de Uso

### CLI
```bash
# Top 10 produtos mais vendidos
python main.py -q "Quais são os 10 produtos mais vendidos?"

# Vendas por categoria
python main.py -q "Qual é o valor total de vendas por categoria?"

# Clientes com mais compras
python main.py -q "Quais são os 5 clientes que fizeram mais compras?"
```

### Python Script
```python
from app.cli import build_pipeline

pipeline = build_pipeline()
answer = pipeline.ask("Qual é o preço médio dos produtos?")
print(answer.formatted_answer)
```

## 📝 Licença

Este projeto está licenciado sob a MIT License - veja o arquivo LICENSE para detalhes.


**Última atualização:** Abril de 2026
