# PRD — BiotecPredict
## Plataforma de Manufatura Preditiva

**Versão**: 1.1.0  
**Data**: Dezembro de 2026  
**Autora**: Michele Oliveira  
**Status**: MVP concluído

---

## 1. Resumo Executivo

BiotecPredict é uma plataforma web para análise preditiva de qualidade em manufatura biofarmacêutica. A plataforma recebe dados de sensores industriais via upload de CSV, calcula um score de conformidade de processo e aplica um modelo de Machine Learning para predizer o risco de falha do batch — apoiando a decisão do operador em menos de 5 segundos. A decisão final é sempre da Supervisão/Coordenação.

---

## 2. Problema

Processos de fabricação biofarmacêutica (biorreatores, fermentadores) geram grandes volumes de dados de sensores. A análise manual desses dados é:

- **Lenta**: engenheiros revisam planilhas manualmente após o fim do batch
- **Subjetiva**: não há critério padronizado para classificar risco
- **Reativa**: problemas são detectados tarde, após perda de produto

O impacto financeiro de um batch rejeitado varia de dezenas a centenas de milhares de reais, além do risco regulatório (GMP, FDA, ANVISA).

---

## 3. Solução

Uma aplicação web que:

1. **Aceita upload de CSV** com dados de sensores do batch
2. **Valida** os dados, descarta leituras fisicamente impossíveis e sinaliza outliers
3. **Calcula o Compliance Score** por regras determinísticas de processo
4. **Prediz o risco do batch** com RandomForestClassifier
5. **Exibe resultados** em dashboard visual com KPIs, faixas por sensor e histórico

---

## 4. Stakeholders

| Papel | Descrição | Necessidade Principal |
|---|---|---|
| Operador de Manufatura | Faz upload dos dados do turno | Saber rapidamente se o batch está OK |
| Engenheiro de Qualidade | Analisa conformidade de processo | Score detalhado + rastreabilidade |
| Gestor de Produção | Acompanha performance geral | Histórico de lotes com score e risco |
| Cientista de Dados | Mantém o modelo ML | Variáveis, classes e importância do modelo |

---

## 5. Escopo do MVP

### Incluído

- Upload de arquivo CSV com dados de sensores
- Processamento e validação de dados
- Cálculo de Manufacturing Compliance Score
- Predição de risco com RandomForest (LOW/MEDIUM/HIGH RISK)
- Dashboard com os indicadores do último lote ou de qualquer outro, e o histórico de lotes
- API REST documentada (Swagger)
- Testes automatizados (pytest, Vitest, Cypress e Postman)
- CI/CD com GitHub Actions

### Fora do Escopo (V2)

- Autenticação de usuários
- Alertas em tempo real (WebSocket)
- Integração direta com equipamentos (OPC-UA, SCADA)
- Relatórios em PDF
- Modelo customizável por usuário

---

## 6. Requisitos Funcionais

### F01 — Upload de CSV

- **Ator**: Operador
- **Descrição**: O usuário faz upload de um arquivo CSV contendo dados de sensores do batch
- **Critérios de aceitação**:
  - A tela aceita somente arquivos `.csv`; a API valida o conteúdo, não a extensão
  - Valida presença das colunas obrigatórias: `temperature`, `pH`, `dissolved_oxygen`, `pressure`, `agitator_speed`
  - Aceita nomes alternativos de coluna, UTF-8 ou cp1252 e o formato do Excel em português (`;` e vírgula decimal)
  - Limite de 10 MB (HTTP 413 acima disso)
  - Rejeita arquivo malformado com HTTP 400 e a causa do erro
  - Retorna o lote (`id`, score, risco), `rows_read`, `rows_discarded` e até 20 `warnings`

**Endpoint**: `POST /api/v1/upload`

---

### F02 — Processamento de Batch

- **Descrição**: Backend processa o CSV ao receber o upload
- **Critérios de aceitação**:
  - Descarta leituras fora do limite físico (inclusive NaN e infinito) e mantém o lote com as demais
  - Rejeita o arquivo se nenhuma leitura for válida; célula vazia ou texto torna o CSV malformado
  - Sinaliza outliers estatísticos sem removê-los, pois podem ser eventos reais de processo
  - Grava lote e leituras em uma única transação, já como `COMPLETED`; uma falha não deixa lote parcial

---

### F03 — Manufacturing Compliance Score

- **Descrição**: Cálculo determinístico de conformidade com especificações de processo
- **Fórmula**: nota de cada leitura (90 a 100 na faixa ideal, 60 a 90 na aceitável, 0 fora dela), média das notas por sensor e, depois, média entre os cinco sensores, com peso igual
- **Faixas por variável** (fonte única: `backend/sensors.py`):

| Variável | Limite físico de entrada | Faixa aceitável | Faixa ideal |
|---|---|---|---|
| Temperatura | 20–45 °C | 20–30 °C | 24–26 °C |
| pH | 4,0–9,0 | 6,5–7,5 | 6,8–7,2 |
| Oxigênio dissolvido | 0–100% | 70–100% | 80–95% |
| Pressão | 0–10 bar | 4,5–6,0 bar | 4,8–5,5 bar |
| Velocidade do agitador | 0–500 RPM | 200–300 RPM | 240–280 RPM |

- **Classificações**:
  - `ACCEPTABLE`: score ≥ 80
  - `WARNING`: score ≥ 45 e < 80
  - `CRITICAL`: score < 45
  - _(threshold de WARNING ajustado de 60 → 45 após correção de penalidade dupla — ver `docs/prompts/03-refatoracao.md`)_

**Endpoint**: `GET /api/v1/compliance/{batch_id}`

---

### F04 — Predição de Risco ML

- **Descrição**: Modelo RandomForestClassifier prediz classe de risco do batch
- **Features de entrada**: temperatura, pH, oxigênio dissolvido, pressão, velocidade do agitador (por sensor, se mais de 10% das leituras do lote estão fora da faixa aceitável)
- **Classes de saída**:
  - `LOW_RISK`: nenhum sensor fora
  - `MEDIUM_RISK`: 1 ou 2 sensores fora
  - `HIGH_RISK`: 3 ou mais sensores fora
- **Saída**: classe prevista + confidence score (0–1)
- **Confiança**: fica perto de 100%, porque o rótulo é uma regra exata. Não é a probabilidade de o lote falhar
- **Independência**: score e risco são sinais distintos e podem divergir (ex.: WARNING com LOW_RISK)

**Endpoint**: `GET /api/v1/prediction/{batch_id}`

---

### F05 — Dashboard Analítico

- **Descrição**: Interface web com visualização de resultados
- **Componentes**:
  - Tabela de batches com status, data, compliance score e risco
  - Cards do lote em exibição (por padrão, o último concluído): compliance score, risco e confiança
  - Detalhes de qualquer lote pelo botão "Ver detalhes" do histórico
  - Card por sensor com média, faixas e alerta quando mais de 10% das leituras saem da faixa aceitável
  - Filtros por score e período, com paginação de 10 lotes
  - Atualização automática a cada 30 segundos
  - Disclaimer sempre visível

---

### F06 — API REST Completa

Todos os endpoints disponíveis:

| Método | Endpoint | Descrição |
|---|---|---|
| `POST` | `/api/v1/upload` | Upload de CSV |
| `GET` | `/api/v1/batches` | Listar lotes, com `skip` e `limit` (até 500) |
| `GET` | `/api/v1/batch/{id}` | Detalhes de um batch |
| `GET` | `/api/v1/batch/{id}/sensors` | Leituras de sensores do batch |
| `GET` | `/api/v1/compliance/{batch_id}` | Compliance score |
| `GET` | `/api/v1/prediction/{batch_id}` | Predição de risco |
| `POST` | `/api/v1/predict` | Predição direta (sem CSV) |
| `GET` | `/api/v1/model/info` | Tipo do modelo, variáveis, classes e importância |
| `GET` | `/health` | Health check da API |

---

## 7. Requisitos Não-Funcionais

### Performance

Metas para lotes de até 10.000 leituras. Arquivos maiores, até 10 MB, são aceitos e demoram mais: cerca de 9 segundos para 320.000 leituras.

| Operação | SLA |
|---|---|
| Upload + processamento de CSV | < 5 segundos |
| Consulta de batch | < 500ms |
| Cálculo de compliance | < 200ms |
| Predição ML | < 1 segundo |
| Carregamento do dashboard | < 2 segundos |

### Disponibilidade

- Containers reiniciam automaticamente (`restart: unless-stopped`) e têm health check

### Segurança

- Validação rigorosa de entrada em todos os endpoints (Pydantic)
- Proteção contra SQL Injection via ORM (SQLAlchemy)
- Limite de 10 MB no navegador, no nginx e na API; o nome do arquivo enviado não é usado nem gravado
- Sem autenticação nem rate limiting nesta versão: uso local, com interface e API acessíveis apenas em localhost

### Manutenibilidade

- Cobertura de testes ≥ 70%
- Docstrings curtas; o detalhamento fica na documentação
- Swagger/OpenAPI disponível em `/docs`
- Arquitetura em camadas: Routes → Services → Repositories → Models

---

## 8. Modelo de Dados

### Batch

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER PK | Identificador único |
| `upload_date` | DATETIME | Data/hora do upload, em UTC |
| `status` | VARCHAR(50) | `COMPLETED` para todo lote gravado pelo upload |
| `compliance_score` | FLOAT | Score de conformidade (0–100) |
| `risk_prediction` | VARCHAR(50) | `LOW_RISK`, `MEDIUM_RISK`, `HIGH_RISK`; nulo se a predição falhar |

A classificação (`ACCEPTABLE`, `WARNING`, `CRITICAL`) não é coluna: é recalculada a partir do score. A confiança também não é gravada; vem de `GET /prediction/{batch_id}`.

### SensorReading

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER PK | Identificador único |
| `batch_id` | INTEGER FK | Referência ao batch |
| `recorded_at` | DATETIME | Timestamp da leitura |
| `temperature` | FLOAT | Temperatura (°C) |
| `ph` | FLOAT | pH |
| `dissolved_oxygen` | FLOAT | Oxigênio dissolvido (%) |
| `pressure` | FLOAT | Pressão (bar) |
| `agitator_speed` | FLOAT | Velocidade do agitador (RPM) |

---

## 9. Stack Tecnológica

### Backend

| Tecnologia | Versão | Função |
|---|---|---|
| Python | 3.11+ | Linguagem principal |
| FastAPI | 0.100+ | Framework web / API REST |
| SQLAlchemy | 2.0+ | ORM |
| SQLite | 3.x | Banco de dados |
| Pydantic | 2.0+ | Validação de dados e schemas |
| scikit-learn | 1.5 | RandomForestClassifier |
| pytest | 9.0 | Testes unitários e de integração |

### Frontend

| Tecnologia | Versão | Função |
|---|---|---|
| React | 18+ | Framework UI |
| TypeScript | 5.0+ | Tipagem estática |
| Vite | 6.4+ | Build tool |
| Vitest | 4.1+ | Testes unitários |
| Cypress | 13+ | Testes E2E |

### DevOps

| Tecnologia | Função |
|---|---|
| GitHub Actions | CI/CD |
| Docker + Docker Compose | Containerização |

---

## 10. User Stories

| ID | Como... | Quero... | Para... |
|---|---|---|---|
| US-01 | Operador | fazer upload de um CSV | registrar o batch processado |
| US-02 | Operador | ver o compliance score imediatamente | saber se o processo está dentro das especificações |
| US-03 | Operador | ver a predição de risco | levar o caso à Supervisão, que decide sobre o lote |
| US-04 | Engenheiro de QA | ver o histórico de batches | rastrear tendências de qualidade |
| US-05 | Engenheiro de QA | filtrar batches por classificação e abrir seus detalhes | focar nos batches CRITICAL |
| US-06 | Gestor | ver o score e o risco de cada lote no histórico | acompanhar os lotes produzidos |
| US-07 | Cientista de Dados | consultar as informações do modelo | entender quais variáveis ele usa |

---

## 11. Critérios de Aceitação Globais

- [x] Upload de CSV funciona de ponta a ponta
- [x] Compliance score é calculado com classificação correta
- [x] Predição ML retorna LOW/MEDIUM/HIGH_RISK com confidence
- [x] Dashboard exibe todos os batches e permite ver detalhes
- [x] Testes automatizados passam com cobertura ≥ 70%
- [x] Swagger disponível em `/docs`
- [x] CI/CD executa testes em PR e push para `develop`
- [x] Documentação atualizada (README, PRD, diagramas)

---

## 12. Diagrama de Arquitetura

```mermaid
graph TB
    subgraph Frontend ["Frontend (React + TypeScript + Vite — :3000)"]
        UI[Upload Page]
        DASH[Dashboard Page]
        SVC[dashboardApi.ts]
    end

    subgraph Backend ["Backend (FastAPI + Python — :8001)"]
        direction TB
        ROUTES[Routes Layer<br/>batch / compliance / prediction]
        SERVICES[Services Layer<br/>BatchService / ComplianceService / MLService]
        REPOS[Repository Layer<br/>BatchRepository / SensorReadingRepository]
        PROCS[Processors<br/>csv_processor / data_cleaner / data_validator]
    end

    subgraph ML ["ML Pipeline (scikit-learn)"]
        RF[RandomForestClassifier]
    end

    subgraph DB ["Persistência"]
        SQLITE[(SQLite<br/>Biotecpredict.db)]
    end

    UI -- "POST /api/v1/upload" --> ROUTES
    DASH --> SVC
    SVC -- "GET /api/v1/..." --> ROUTES
    ROUTES --> SERVICES
    SERVICES --> REPOS
    SERVICES --> PROCS
    SERVICES --> RF
    REPOS --> SQLITE
```

---

## 13. Diagrama de Fluxo de Dados — Upload de CSV

```mermaid
sequenceDiagram
    actor Operador
    participant UI as React Frontend
    participant API as FastAPI
    participant PROC as csv_processor
    participant VAL as data_validator
    participant SVC as BatchService
    participant ML as MLService
    participant COMP as ComplianceService
    participant DB as SQLite

    Operador->>UI: Seleciona arquivo CSV
    UI->>API: POST /api/v1/upload (multipart/form-data)
    API->>SVC: process_csv_upload(conteúdo)
    SVC->>PROC: Lê o CSV e mapeia os nomes das colunas
    PROC-->>SVC: leituras
    SVC->>VAL: Descarta leituras fora do limite físico
    VAL-->>SVC: leituras válidas + avisos
    alt nenhuma leitura válida ou CSV malformado
        SVC-->>API: ValueError
        API-->>UI: HTTP 400, nada é gravado
    else
        SVC->>SVC: DataCleaner sinaliza outliers (não remove)
        SVC->>COMP: calculate_compliance_score(leituras)
        COMP-->>SVC: score
        SVC->>ML: predict_risk(leituras)
        ML-->>SVC: classe de risco (nula se falhar)
        SVC->>DB: Grava lote COMPLETED e leituras em uma transação
        API-->>UI: lote, rows_read, rows_discarded, warnings
        UI-->>Operador: Resultado exibido
    end
```

---

## 14. Diagrama de Entidade-Relacionamento

```mermaid
erDiagram
    BATCH {
        int id PK
        datetime upload_date "UTC"
        string status
        float compliance_score
        string risk_prediction "nulo se a predição falhar"
    }

    SENSOR_READING {
        int id PK
        int batch_id FK
        datetime recorded_at
        float temperature
        float ph
        float dissolved_oxygen
        float pressure
        float agitator_speed
    }

    BATCH ||--o{ SENSOR_READING : "contém"
```

---

## 15. Diagrama de Componentes — Frontend

```mermaid
graph TD
    APP[App.tsx<br/>BrowserRouter] --> LAYOUT[Layout.tsx<br/>Navigation + rodapé]
    LAYOUT --> UP["Página Upload (/)"]
    LAYOUT --> DB["Página Dashboard (/dashboard)"]
    UP --> MAST[Masthead]
    DB --> MAST
    UP --> CARD[UploadCard<br/>arrastar e soltar]
    DB --> DASH[Dashboard<br/>KPIs, sensores, filtros, tabela]
    DASH --> SENSOR[SensorCard]
    DASH --> FILTER[FilterSelect]
    DASH --> SVC[dashboardApi.ts]
    CARD -- "fetch /api/v1/upload" --> PROXY
    SVC -- "fetch /api/v1/..." --> PROXY[Proxy do Vite ou nginx]
    PROXY --> FASTAPI[FastAPI]
```

---

## 16. Diagrama de Pipeline ML

```mermaid
flowchart LR
    subgraph Treino ["Treino (em memória, no primeiro uso)"]
        DS[32 combinações\nde sensores dentro/fora] --> RF_FIT["RandomForest.fit\nn_estimators=100"]
    end

    subgraph Inferência ["Inferência"]
        BATCH_DATA[(SensorReadings\ndo Batch)] --> AGG[Contar leituras\nfora da faixa]
        AGG --> FLAGS[Indicar sensores com\nmais de 10% fora]
        FLAGS --> PREDICT[predict_proba]
        PREDICT --> OUT[LOW_RISK\nMEDIUM_RISK\nHIGH_RISK\n+ confidence]
    end

    RF_FIT -.-> PREDICT
```

---

## 17. Diagrama de Camadas — Arquitetura Backend

```mermaid
graph TB
    subgraph Layer1 ["Camada de Apresentação (API)"]
        R1[batch.py]
        R2[compliance.py]
        R3[prediction.py]
    end

    subgraph Layer2 ["Camada de Serviços (Business Logic)"]
        S1[BatchService]
        S2[ComplianceService]
        S3[MLService]
    end

    subgraph Layer3 ["Camada de Repositórios (Data Access)"]
        RP1[BatchRepository]
        RP2[SensorReadingRepository]
    end

    subgraph Layer4 ["Camada de Modelos (ORM)"]
        M1[Batch]
        M2[SensorReading]
    end

    subgraph Layer5 ["Persistência"]
        DB[(SQLite)]
    end

    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer2 --> PROC[Processors\ncsv / validator / cleaner]
    Layer3 --> Layer4
    Layer4 --> Layer5
```

---

## 18. Diagrama de CI/CD

```mermaid
flowchart TD
    PR[PR ou push para develop] --> CI
    MAIN[PR para main ou push em release/*] --> LINT_ONLY[release-lint.yml<br/>apenas lint]
    TAG[Tag v*] --> CD
    MANUAL[Disparo manual] --> E2E[e2e-tests.yml<br/>Cypress]

    subgraph CI ["ci.yml: jobs em paralelo"]
        BL[backend-lint<br/>flake8]
        BT[backend-tests<br/>pytest + cobertura]
        FL[frontend-lint<br/>ESLint]
        FT[frontend-tests<br/>Vitest + cobertura]
        API[api-integration-tests<br/>Newman]
        BL & BT & FL & FT & API --> ST[build-status]
    end

    subgraph CD ["cd.yml"]
        BUILD[docker compose build] --> HEALTH[Sobe os containers<br/>e confere /health]
    end
```

---

## 19. Glossário

| Termo | Definição |
|---|---|
| Batch | Lote de produção — uma execução completa de um processo biofarmacêutico |
| Biorreator | Equipamento onde ocorre o processo de fermentação/crescimento celular |
| Compliance Score | Pontuação de 0–100 que mede a conformidade do processo com as especificações |
| DO | Dissolved Oxygen — oxigênio dissolvido no meio de cultivo |
| GMP | Good Manufacturing Practice — normas regulatórias de manufatura farmacêutica |
| RandomForest | Algoritmo de ensemble de árvores de decisão para classificação |
| ORM | Object-Relational Mapper — abstração que mapeia objetos Python para tabelas do banco |
| RPM | Rotações por minuto — unidade de medida da velocidade do agitador |

---
