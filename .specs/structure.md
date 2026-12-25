# Estrutura do Projeto - BiotecPredict

Organização de diretórios: backend Python (processamento, ML e API) e frontend React (dashboard e visualizações).

---

## Estrutura de Diretórios

```
/
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py          # Busca de lote e leituras compartilhada entre rotas
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── batch.py             # POST /upload · GET /batches · GET /batch/{id} · GET /batch/{id}/sensors
│   │       ├── compliance.py        # GET /compliance/{batch_id}
│   │       └── prediction.py        # GET /prediction/{batch_id} · POST /predict · GET /model/info
│   │
│   ├── db/
│   │   ├── database.py              # Engine SQLite · SessionLocal · get_db() · init_db()
│   │   └── repository.py            # BatchRepository · SensorReadingRepository
│   │
│   ├── ml/
│   │   ├── __init__.py
│   │   └── model.py                 # RandomForestClassifier: treino em memória + inferência
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── batch.py                 # Modelo ORM Batch (id INTEGER PK)
│   │   └── sensor_reading.py        # Modelo ORM SensorReading (campo: recorded_at)
│   │
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── csv_processor.py         # Leitura e parsing de CSV com mapeamento de aliases de colunas
│   │   ├── data_validator.py        # Validação de ranges físicos (temp 20-45 · pH 4-9 · DO 0-100 · pressão 0-10 · RPM 0-500)
│   │   └── data_cleaner.py          # Detecção de outliers (não remove leituras)
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── batch.py                 # Respostas da API e SensorInput
│   │
│   ├── scripts/                     # Usados na construção do projeto; não fazem parte da execução
│   │   ├── generate_api_docs.py     # Geração de documentação da API
│   │   └── generate_docstrings.py   # Geração de docstrings
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── batch_service.py         # Orquestração: CSV → validação → compliance → ML → gravação em uma transação
│   │   ├── compliance_service.py    # Cálculo do Manufacturing Compliance Score
│   │   └── ml_service.py            # Predição de risco com RandomForest
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── fixtures/                # Dados de teste compartilhados (pytest · Postman · E2E)
│   │   │   └── csv/
│   │   │       ├── README.md                    # Documentação dos cenários de teste
│   │   │       ├── control/                     # Comportamento correto (golden path + fronteiras)
│   │   │       │   ├── valid_ideal.csv              # Valores nos ranges ideais → ACCEPTABLE
│   │   │       │   ├── valid_acceptable.csv         # Valores aceitáveis mas não ideais
│   │   │       │   ├── valid_boundary.csv           # Limites do DataValidator
│   │   │       │   ├── batch_sensor_low/medium/high_risk.csv  # Lotes grandes (100 linhas) por classe
│   │   │       │   ├── boundary_acceptable_warning_*.csv      # Fronteira exata 80 (ACCEPTABLE/WARNING)
│   │   │       │   ├── boundary_warning_critical_*.csv        # Fronteira exata 45 (WARNING/CRITICAL)
│   │   │       │   └── single/two/four/five_sensors_out.csv   # 1, 2, 4 e 5 sensores fora do aceitável
│   │   │       ├── bugs/                        # Regressão dos bugs de cálculo corrigidos
│   │   │       │   ├── warning_zone.csv             # WARNING + LOW_RISK (esperado por design)
│   │   │       │   ├── critical_zone.csv            # Regressão: ML deveria prever HIGH_RISK
│   │   │       │   ├── single_sensor_out_temperature.csv    # Regressão: ML deveria prever MEDIUM_RISK
│   │   │       │   ├── three_sensors_out.csv        # Regressão: ML deveria prever HIGH_RISK
│   │   │       │   ├── outlier_masked_by_average.csv        # Regressão: outlier isolado mascarado pela média
│   │   │       │   └── rounding_boundary_inconsistency.csv  # Regressão: score "45.0" com classificação inconsistente
│   │   │       ├── performance/
│   │   │       │   └── valid_large_500rows.csv      # 500 linhas para performance (SLA < 5s)
│   │   │       └── rejected/                    # Upload deve dar HTTP 400
│   │   │           ├── invalid_empty.csv            # Arquivo vazio
│   │   │           ├── invalid_missing_columns.csv  # Colunas ausentes
│   │   │           ├── invalid_wrong_types.csv       # Tipos errados
│   │   │           └── invalid_out_of_range.csv      # Fora do range do DataValidator
│   │   └── pytest/
│   │       ├── __init__.py
│   │       ├── conftest.py          # Fixtures: test_engine (StaticPool) · db_session · client
│   │       ├── unit/test_processors.py
│   │       ├── integration/         # test_api_integration.py · test_fixtures_csv.py
│   │       ├── repositories/test_batch_repository.py
│   │       ├── database/            # test_database.py · test_db_config.py
│   │       └── test_services/       # test_compliance_service.py · test_ml_service.py
│   │
│   ├── main.py                      # Entry point FastAPI · routers · health check · /
│   ├── sensors.py                   # Faixas dos sensores: fonte única do backend
│   ├── setup_db.py                  # Script de inicialização e seed do banco
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout/
│   │   │   │   ├── Layout.tsx
│   │   │   │   ├── Navigation.tsx
│   │   │   │   └── *.module.css
│   │   │   ├── Masthead/                # Faixa com a marca
│   │   │   ├── UploadCard/
│   │   │   │   ├── UploadCard.tsx
│   │   │   │   └── UploadCard.css
│   │   │   └── Dashboard/
│   │   │       ├── Dashboard.tsx
│   │   │       ├── dashboardApi.ts
│   │   │       └── Dashboard.css
│   │   │
│   │   ├── pages/
│   │   │   ├── Upload/
│   │   │   │   └── Upload.tsx
│   │   │   └── Dashboard/
│   │   │       └── Dashboard.tsx
│   │   │
│   │   ├── styles/tokens.css        # Tokens do design system (ver frontend/DESIGN.md)
│   │   └── App.tsx                  # BrowserRouter · Layout · Routes (/ e /dashboard)
│   │
│   ├── cypress/e2e/                 # upload · dashboard · filtros e paginação
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts               # port 3000 · proxy /api → http://localhost:8001
│
├── docs/
│   ├── PRD.md                           # Product Requirements Document completo
│   ├── DIAGRAMAS.md                     # 9 diagramas Mermaid (Arquitetura · ER · Sequência · ML · CI/CD · estados)
│   ├── analise-resultados.md            # Guia de interpretação de resultados (indicadores, faixas, cenários)
│   ├── cenarios-de-uso.md               # 3 cenários de uso com comandos curl e respostas esperadas
│   ├── consideracao-sobre-IAs.md        # Consideração crítica sobre o uso de IA
│   ├── m07-saida-incorreta-ia.md        # Casos de saída incorreta da IA
│   ├── openapi.yaml                     # Contrato da API
│   ├── postman/
│   │   └── BiotecPredict.postman_collection.json  # Coleção com testes para todos os endpoints
│   └── prompts/                         # Prompts usados em cada etapa (01 a 07)
│
├── deploy/
│   ├── docker-compose.yml       # Orquestra backend + frontend + bind mount do banco
│   ├── Dockerfile.backend       # Python 3.11-slim + uvicorn
│   ├── Dockerfile.frontend      # Node 20 build → nginx Alpine serve
│   ├── nginx.conf               # Proxy /api e /health para backend; SPA fallback
│   ├── start.bat                # start / stop / restart / logs / status / clean (Windows)
│   └── start.sh                 # Mesmo para Mac/Linux
│
├── scripts/
│   └── project-planning/            # Scripts de issues, branches e board do GitHub
│
├── .github/
│   └── workflows/
│       ├── ci.yml                   # Lint · pytest · Vitest · Newman (PR e push em develop)
│       ├── release-lint.yml         # Apenas lint (PR para main e push em release/*)
│       ├── cd.yml                   # Build das imagens e health check (tags v*)
│       ├── e2e-tests.yml            # Cypress, disparo manual
│       └── project-automation.yml   # Project Board
│
├── .specs/                          # Contexto permanente do agente (specs, arquitetura, processos)
│   ├── product.md
│   ├── tech.md
│   ├── structure.md
│   ├── requirements.md
│   ├── compliance.md
│   ├── deploy.md
│   ├── ci-cd.md
│   ├── gitflow.md
│   └── localizacao.md
│
├── .dockerignore
├── .env.example
├── .venv.example                    # Passos para criar o ambiente virtual
├── CLAUDE.md                        # Orientações para agentes de código
├── README.md
└── LICENSE
```

---

## Responsabilidades por Camada

### `backend/api/routes/`

Endpoints REST da API.

| Arquivo | Endpoints |
|---|---|
| `batch.py` | POST /api/v1/upload · GET /api/v1/batches · GET /api/v1/batch/{id} · GET /api/v1/batch/{id}/sensors |
| `compliance.py` | GET /api/v1/compliance/{batch_id} |
| `prediction.py` | GET /api/v1/prediction/{batch_id} · POST /api/v1/predict · GET /api/v1/model/info |
| `main.py` | GET /health · GET / |

> Todos os routers importam `get_db` de `backend.db.database` (sem redefinição local).

---

### `backend/processors/`

Processamento de dados brutos — camada TRANSFORM do ETL.

| Arquivo | Responsabilidade | Ranges validados |
|---|---|---|
| `csv_processor.py` | Leitura e parsing de CSV | — |
| `data_validator.py` | Validação de ranges físicos | temp 20-45°C · pH 4-9 · DO 0-100% · pressão 0-10 bar · RPM 0-500 |
| `data_cleaner.py` | Sinaliza outliers, sem remover leituras | — |

---

### `backend/services/`

Lógica de negócio — orquestração e cálculos.

| Arquivo | Responsabilidade |
|---|---|
| `batch_service.py` | Pipeline completo: CSV → validação → outliers → compliance → ML → gravação como COMPLETED |
| `compliance_service.py` | Score 0-100 por regras determinísticas; faixas aceitável e ideal por sensor |
| `ml_service.py` | RandomForestClassifier: LOW_RISK / MEDIUM_RISK / HIGH_RISK + confidence |

**Ranges do ComplianceService** (diferentes do DataValidator — mais restritivos):

| Sensor | Aceitável | Ideal |
|---|---|---|
| temperature | 20–30°C | 24–26°C |
| ph | 6.5–7.5 | 6.8–7.2 |
| dissolved_oxygen | 70–100% | 80–95% |
| pressure | 4.5–6.0 bar | 4.8–5.5 bar |
| agitator_speed | 200–300 RPM | 240–280 RPM |

---

### `backend/db/`

Persistência de dados.

| Arquivo | Responsabilidade |
|---|---|
| `database.py` | Engine SQLite · `get_db()` · `SessionLocal` · `Base` |
| `repository.py` | `BatchRepository` · `SensorReadingRepository` (pattern Repository) |

> `get_db()` é a única definição usada — importada por todos os routers via `from backend.db.database import get_db`.

**Banco de dados — local único, sem duplicação:**

| Ambiente | Arquivo/URL | Como é definido |
|---|---|---|
| Oficial (dev local, sem Docker) | `backend/data/Biotecpredict.db` | Default de `database.py`, ancorado em `__file__` (não no cwd de quem roda o processo — evita gerar cópias em lugares diferentes conforme o comando usado para subir o backend) |
| Oficial (Docker) | `/app/data/Biotecpredict.db` no container, com **bind mount** para `backend/data/Biotecpredict.db` no host | `DATABASE_URL` + volume definidos em `deploy/docker-compose.yml` — é o mesmo arquivo físico do cenário "dev local", visível e abrível fora do Docker (ex: DB Browser for SQLite), não um volume nomeado opaco |
| Teste (pytest) | SQLite **in-memory** (`sqlite:///:memory:`), um por função de teste | `tests/pytest/conftest.py` (`test_engine` fixture) — nunca toca disco, isolado por teste |

`DATABASE_TEST_URL` não existe mais como variável lida pelo código — a suíte de testes nunca usa
arquivo em disco, então não há um segundo `.db` de teste para manter sincronizado.

---

### `backend/tests/`

Suíte de testes organizada em duas camadas:

| Diretório | Propósito |
|---|---|
| `tests/fixtures/csv/` | CSVs compartilhados por pytest, Postman e E2E, organizados por propósito: `control/` (comportamento correto), `bugs/` (regressão dos bugs de cálculo corrigidos), `rejected/` (upload deve dar HTTP 400), `performance/` (teste de carga) — ver `tests/fixtures/csv/README.md` |
| `tests/pytest/conftest.py` | `test_engine` (SQLite in-memory + StaticPool) · `db_session` · `client` (override get_db) |
| `tests/pytest/integration/test_api_integration.py` | Todos os endpoints |
| `tests/pytest/integration/test_fixtures_csv.py` | Score, classificação e risco esperados de cada fixture CSV |
| `tests/pytest/unit/` · `test_services/` · `repositories/` · `database/` | Processadores, serviços, repositórios e banco |

---

### `frontend/components/`

Componentes reutilizáveis da interface.

| Componente | Responsabilidade |
|---|---|
| `Layout` | Navegação, conteúdo e rodapé |
| `Masthead` | Faixa com a marca no topo das páginas |
| `UploadCard` | Interface de drag-and-drop para upload de CSV |
| `Dashboard` | Tabela de batches com filtros + cards de KPI (compliance score, risk, sensor data) |

---

### `frontend/pages/`

Páginas da aplicação (rotas).

| Página | Rota | Responsabilidade |
|---|---|---|
| `Upload` | `/` | Interface principal de upload de CSV |
| `Dashboard` | `/dashboard` | KPIs do último lote, sensores e histórico |

---

### `docs/`

Documentação do projeto.

| Arquivo/Pasta | Conteúdo |
|---|---|
| `PRD.md` | Product Requirements Document (requisitos, modelo de dados, stack, user stories, diagramas) |
| `DIAGRAMAS.md` | 9 diagramas Mermaid: arquitetura, ER, sequência, compliance, ML, frontend, backend, CI/CD, estados |
| `postman/BiotecPredict.postman_collection.json` | Coleção Postman com testes para todos os endpoints (variável `{{base_url}}`) |
| `openapi.yaml` | Contrato da API |
| `cenarios-de-uso.md` | 3 cenários com respostas reais da API |
| `analise-resultados.md` | Interpretação do score, do risco e do dashboard |
| `prompts/` | 7 arquivos com prompts organizados por etapa de desenvolvimento |

---

## Convenções

- Nomes de arquivos e pastas em `snake_case` no backend (Python)
- Nomes de componentes em `PascalCase` no frontend (React/TypeScript)
- Arquivos de serviço frontend em `camelCase`
- Cada módulo tem responsabilidade única e bem definida
- Lógica de negócio fica em `services/`, nunca em `api/routes/`
- Processamento de dados fica em `processors/`, nunca em `services/`
- Imports sempre usam caminho absoluto a partir de `backend.*` (ex: `from backend.db.database import get_db`)

---

## Pipeline ETL Distribuído

O BiotecPredict implementa um **pipeline ETL distribuído** seguindo o padrão de **Clean Architecture**:

| Etapa | Componente | Responsabilidade | Localização |
|---|---|---|---|
| **EXTRACT** | API REST | Recebe arquivo CSV | `api/routes/batch.py` — POST /upload |
| **TRANSFORM** | Processors | Parsing · validação de ranges · aviso de outliers | `processors/csv_processor.py` · `data_validator.py` · `data_cleaner.py` |
| **LOAD** | Services + DB | Persistência em SQLite | `services/batch_service.py` + `db/repository.py` |
| **ANALYZE** | Services | Score de compliance + predição ML | `services/compliance_service.py` · `ml_service.py` |
| **SERVE** | API REST | Exposição dos resultados | `api/routes/compliance.py` · `prediction.py` |
| **VISUALIZE** | Frontend | Dashboard interativo | `frontend/src/pages/` · `components/` |

### Fluxo Completo

```
CSV Upload (EXTRACT)
    ↓
backend/api/routes/batch.py          → recebe multipart/form-data
    ↓
backend/processors/csv_processor.py  → parsing em lista de dicts
    ↓
backend/processors/data_validator.py → validação de ranges físicos
    ↓
backend/processors/data_cleaner.py   → aviso de outliers, sem remoção
    ↓
backend/services/compliance_service.py → score
    ↓
backend/services/ml_service.py       → risco (nulo se falhar)
    ↓
backend/db/repository.py             → Batch + SensorReadings em uma transação
    ↓
SQLite (Biotecpredict.db)            → persistência
    ↓
GET /compliance/{id} e /prediction/{id} → recalculados a partir das leituras salvas
    ↓
frontend/src/pages/Dashboard         → KPIs, sensores e histórico
```

---

**Versão**: 0.3.0
**Data**: Dezembro de 2026
**Status**: ✅ Estrutura Implementada e Testada
