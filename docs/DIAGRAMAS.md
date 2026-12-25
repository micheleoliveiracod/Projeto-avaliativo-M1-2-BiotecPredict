# Diagramas — BiotecPredict

Diagramas técnicos do projeto BiotecPredict em formato Mermaid (renderizáveis no GitHub e VSCode).

---

## 1. Arquitetura Geral do Sistema

```mermaid
graph TB
    subgraph Client ["Cliente (Browser)"]
        UI_UP[Página de Upload]
        UI_DB[Dashboard]
    end

    subgraph FE ["Frontend — React + TypeScript + Vite (:3000)"]
        ROUTER[React Router]
        LAYOUT[Layout / Navbar]
        SVC_API[dashboardApi.ts — fetch]
        PROXY[Vite Proxy /api → :8001]
    end

    subgraph BE ["Backend — FastAPI + Python (:8001)"]
        subgraph ROUTES ["Rotas"]
            R_BATCH["/batch"]
            R_COMP["/compliance"]
            R_PRED["/prediction"]
        end
        subgraph SERVICES ["Serviços"]
            S_BATCH[BatchService]
            S_COMP[ComplianceService]
            S_ML[MLService]
        end
        subgraph PROC ["Processadores"]
            P_CSV[csv_processor]
            P_VAL[data_validator]
            P_CLEAN[data_cleaner]
        end
        subgraph REPOS ["Repositórios"]
            RP_BATCH[BatchRepository]
            RP_SENSOR[SensorReadingRepository]
        end
    end

    subgraph STORAGE ["Persistência"]
        DB[(SQLite\nBiotecpredict.db)]
    end

    Client --> ROUTER
    ROUTER --> LAYOUT
    LAYOUT --> SVC_API
    SVC_API --> PROXY
    UI_UP -- "upload" --> PROXY
    PROXY --> ROUTES
    ROUTES --> SERVICES
    SERVICES --> PROC
    SERVICES --> REPOS
    REPOS --> DB
```

---

## 2. Diagrama de Entidade-Relacionamento (ER)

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
        int       id               PK
        int       batch_id         FK
        datetime  recorded_at
        float     temperature
        float     ph
        float     dissolved_oxygen
        float     pressure
        float     agitator_speed
    }

    BATCH ||--o{ SENSOR_READING : "1 batch → N leituras"
```

---

## 3. Fluxo de Upload de CSV (Sequência)

```mermaid
sequenceDiagram
    actor Op as Operador
    participant FE as Frontend (React)
    participant API as FastAPI
    participant SVC as BatchService
    participant PROC as CSVProcessor
    participant VAL as DataValidator
    participant COMP as ComplianceService
    participant ML as MLService
    participant DB as SQLite

    Op->>FE: Seleciona arquivo CSV
    FE->>API: POST /api/v1/upload (multipart/form-data)
    API->>SVC: process_csv_upload(conteúdo)
    SVC->>PROC: Lê o CSV e mapeia os nomes das colunas
    PROC-->>SVC: leituras
    SVC->>VAL: Descarta leituras fora do limite físico
    VAL-->>SVC: leituras válidas + avisos
    alt nenhuma leitura válida ou CSV malformado
        SVC-->>API: ValueError
        API-->>FE: HTTP 400, nada é gravado
    else
        SVC->>SVC: DataCleaner sinaliza outliers (não remove)
        SVC->>COMP: calculate_compliance_score(leituras)
        COMP-->>SVC: score
        SVC->>ML: predict_risk(leituras)
        ML-->>SVC: classe de risco (nula se falhar)
        SVC->>DB: Grava lote COMPLETED e leituras em uma transação
        API-->>FE: lote, rows_read, rows_discarded, warnings
        FE-->>Op: Resultado exibido
    end
```

---

## 4. Fluxo de Cálculo do Compliance Score

```mermaid
flowchart TD
    START([Leituras válidas do lote]) --> EACH[Nota de cada leitura, por sensor]
    EACH --> RANGE{Onde está o valor?}
    RANGE -- "faixa ideal" --> I[90 a 100]
    RANGE -- "faixa aceitável" --> A[60 a 90]
    RANGE -- "fora da aceitável" --> Z[0]
    I & A & Z --> SENSOR[Média das notas em cada sensor]
    SENSOR --> AVG[Média entre os 5 sensores,<br/>arredondada em 2 casas]
    AVG --> CLASS{Score?}
    CLASS -- "≥ 80" --> ACC[ACCEPTABLE]
    CLASS -- "≥ 45 e < 80" --> WARN[WARNING]
    CLASS -- "< 45" --> CRIT[CRITICAL]
```

---

## 5. Pipeline de Machine Learning

```mermaid
flowchart TB
    subgraph TRAIN ["Treino (em memória, no primeiro uso)"]
        direction LR
        DS[32 combinações\nde sensores dentro/fora] --> RF_FIT["RandomForest.fit\nn_estimators=100"]
    end

    subgraph INFER ["Inferência"]
        direction LR
        BATCH[(Batch Readings)] --> AGGR[Contar leituras\nfora da faixa]
        AGGR --> FLAGS[Indicar sensores com\nmais de 10% fora]
        FLAGS --> PRED[predict_proba]
        PRED --> OUT(["LOW_RISK\nMEDIUM_RISK\nHIGH_RISK\n+ confidence"])
    end

    RF_FIT -.-> PRED
```

---

## 6. Diagrama de Componentes — Frontend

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

## 7. Diagrama de Camadas — Backend (Clean Architecture)

```mermaid
graph TB
    EXT([HTTP Request]) --> A

    subgraph A ["Camada de API (Rotas)"]
        A1[batch.py]
        A2[compliance.py]
        A3[prediction.py]
    end

    A --> B

    subgraph B ["Camada de Serviços (Business Logic)"]
        B1[BatchService]
        B2[ComplianceService]
        B3[MLService]
    end

    B --> C
    B --> D

    subgraph C ["Camada de Processamento"]
        C1[csv_processor.py]
        C2[data_validator.py]
        C3[data_cleaner.py]
    end

    subgraph D ["Camada de Repositórios (Data Access)"]
        D1[BatchRepository]
        D2[SensorReadingRepository]
    end

    D --> E

    subgraph E ["Camada de Modelos (ORM)"]
        E1[Batch]
        E2[SensorReading]
    end

    E --> F[(SQLite\nBiotecpredict.db)]
```

---

## 8. Pipeline de CI/CD (GitHub Actions)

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

## 9. Estados de um Batch

```mermaid
stateDiagram-v2
    [*] --> Processando : POST /upload
    Processando --> Rejeitado : CSV malformado ou<br/>nenhuma leitura válida (HTTP 400)
    Processando --> COMPLETED : Lote e leituras gravados<br/>em uma única transação
    Rejeitado --> [*] : Nada é gravado
    COMPLETED --> [*] : Disponível no dashboard

    note right of COMPLETED
        compliance_score calculado
        risk_prediction definido, ou nulo se a predição falhar
    end note
```

O processamento acontece dentro da própria requisição, por isso `COMPLETED` é o único estado gravado pelo upload.

---