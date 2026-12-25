# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

BiotecPredict recebe um CSV de leituras de sensores de um biorreator (um arquivo = um lote), calcula um Manufacturing Compliance Score determinístico e uma predição de risco por RandomForest, e mostra tudo em um dashboard React. Backend FastAPI + SQLite, frontend React 18 + Vite.

## Comandos

### Backend (Python 3.11 no CI e no Docker)

Os módulos importam `backend.*`, então o servidor precisa subir **da raiz do repositório** (`cd backend && uvicorn main:app` falha com `ModuleNotFoundError`).

```bash
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8001   # 8001 = porta do proxy do Vite e do Postman

cd backend
pytest tests/pytest/                                      # suíte completa
pytest tests/pytest/test_services/test_ml_service.py      # um arquivo
pytest tests/pytest/ -k compliance                        # por nome
flake8 . --select=E9,F63,F7,F82                           # único lint do backend que bloqueia o CI
black . && isort .                                        # linha de 127; no CI são só informativos
```

O pytest usa `tests/pytest/pytest.ini`: sempre passe o caminho `tests/pytest/`. Markers novos precisam ser declarados no ini (`--strict-markers`).

`python backend/setup_db.py` faz `drop_all` antes de popular o banco com um lote de exemplo: apaga os dados locais.

### Frontend (em `frontend/`)

```bash
npm ci
npm run dev                                               # porta 3000, proxy /api -> localhost:8001
npm run build                                             # tsc + vite build
npx vitest run                                            # suíte completa (npm test abre em modo watch)
npx vitest run src/components/UploadCard                  # um componente
npm run lint                                              # --max-warnings 0; bloqueia o CI
npm run test:e2e -- --spec "cypress/e2e/upload.cy.ts"     # Cypress; exige frontend e backend no ar
```

### Docker

`deploy/start.sh` ou `deploy/start.bat` (`start|stop|restart|logs|status|clean`). Frontend em http://localhost (nginx repassa `/api/`), API em http://localhost:8000, Swagger em `/docs`.

## Arquitetura

Fluxo do `POST /api/v1/upload`, orquestrado por `BatchService.process_csv_upload`:

`CSVProcessor` (mapeia aliases de colunas) → `DataValidator` (descarta linhas fora do range físico) → `DataCleaner` (sinaliza outliers) → `ComplianceService` → `MLService` → grava `Batch` `COMPLETED` e `SensorReading` em uma única transação. Uma falha não deixa lote parcial.

- Linhas inválidas são descartadas e o lote segue; só há HTTP 400 se nenhuma sobrar ou se o CSV for malformado. NaN e infinito contam como fora do limite; célula vazia ou texto torna o CSV malformado. O upload devolve `rows_read`, `rows_discarded` e até 20 `warnings`.
- Aceita UTF-8 com ou sem BOM, cp1252 e o formato do Excel em português (`;` e vírgula decimal). Limite de 10 MB no backend, na tela e no nginx.
- O banco grava UTC sem fuso; a API sempre devolve com fuso.
- `DataCleaner` detecta outliers, mas **não os remove**, de propósito: podem ser eventos reais de processo.
- `GET /compliance/{id}` e `GET /prediction/{id}` recalculam a partir das leituras salvas. O score e o risco gravados em `Batch` são os do momento do upload e podem divergir se a lógica mudar.
- Não há migrations: as tabelas são criadas por `create_all` no import de `backend/main.py`, que não altera tabelas já existentes.

### Duas métricas que podem divergir

- **Compliance score** (`services/compliance_service.py`) mede qualidade: proximidade da faixa *ideal*. Pontua cada leitura e depois tira a média das notas, nunca a média dos valores brutos. `>= 80` ACCEPTABLE, `>= 45` WARNING, abaixo CRITICAL.
- **Risco** (`ml/model.py`) mede quantos sensores romperam a faixa *aceitável*: 0 LOW, 1-2 MEDIUM, 3+ HIGH. Um sensor conta quando mais de 10% das suas leituras saem da faixa.

Um lote WARNING com LOW_RISK é esperado, não bug. Contexto em `docs/analise-resultados.md` (seção 7.3) e `backend/tests/fixtures/csv/README.md`.

### Faixas e limites duplicados

Ao mudar uma faixa de sensor ou limite de classificação, altere todos os pontos:

- `SENSOR_RANGES` em `backend/sensors.py`, fonte única das faixas e limites físicos no backend; o dashboard recebe as faixas pela API
- `_classify_score` em `compliance_service.py` e `classifyComplianceScore` em `Dashboard.tsx`, para os limites 80 e 45
- `OUT_OF_RANGE_TOLERANCE` em `backend/sensors.py` é o único ponto da tolerância de 10% do risco; o dashboard a recebe pronta em `exceeds_tolerance`
- `EXPECTED` em `test_fixtures_csv.py`
- a tabela de faixas em "Regras de negócio imutáveis", neste arquivo

`physical_min` e `physical_max` são outra coisa: o limite físico de entrada, em geral mais largo. Exceções: temperatura mínima (20) e oxigênio dissolvido máximo (100) coincidem com a faixa aceitável. Leituras além desses dois limites são descartadas na entrada e nunca afetam score nem risco.

### Modelo de ML

Recebe, por sensor, se mais de 10% das leituras do lote estão fora da faixa aceitável, e é treinado em memória no primeiro uso com as 32 combinações possíveis. Nada é salvo em disco. A confiança fica sempre perto de 100%, porque o rótulo é uma regra exata: não a descreva como probabilidade de falha do lote.

### Banco

Padrão: `backend/data/Biotecpredict.db`, o mesmo arquivo dentro e fora do Docker (bind mount). `DATABASE_URL` sobrepõe. Os testes que usam as fixtures `client`/`db_session` rodam em SQLite em memória.

### Frontend

`dashboardApi.ts` concentra as consultas do dashboard; `UploadCard.tsx` faz o envio. Ambos usam `fetch` em `/api/v1/...`, na mesma origem (proxy do Vite ou nginx), por isso a API não habilita CORS.

Em `src/components/`, `IMPLEMENTATION_SUMMARY.md`, `USAGE_EXAMPLE.md` e os `VALIDATION.md` são registros históricos da Sprint 2. Em caso de dúvida, vale o código.

### Dados de teste

- `backend/tests/fixtures/csv/`: os resultados esperados estão tabelados no README da pasta, que deve ser atualizado se o cálculo mudar. `integration/test_fixtures_csv.py` confere todos eles.
- `datasets/simulacao_causa_raiz/`: lotes simulados para análise por um agente externo, não para testar este projeto.

## Regras de negócio imutáveis

Estas regras definem o produto. Não as altere como efeito colateral de outra tarefa: mudar uma delas é decisão de produto e exige atualizar também `.specs/` e `docs/analise-resultados.md`.

**Entrada e validação**
- Um CSV é um lote; cada linha é uma leitura. As cinco variáveis são obrigatórias: temperatura, pH, oxigênio dissolvido, pressão e velocidade do agitador. Nomes de coluna alternativos entram em `CSVProcessor.COLUMN_ALIASES`.
- Basta 1 leitura válida para aceitar o lote; não há mínimo de linhas. Leitura fora do limite físico não é persistida.
- Outlier nunca é removido nem força rebaixamento da classificação: a leitura conta na média como as outras e aparece em `anomalous_readings` (`GET /compliance/{id}`), sinal informativo que não altera o score.

**Score e risco**
- O score é determinístico: média das notas por leitura em cada sensor, depois média entre os sensores. Não troque por mediana, que esconderia uma leitura catastrófica isolada (seção 8.1 de `docs/analise-resultados.md`).
- Nota por leitura: 90-100 na faixa ideal, 60-90 na aceitável, 0 fora dela.
- A classificação sai do score já arredondado e não é coluna do banco: é recalculada a partir de `compliance_score`.
- No risco, um sensor só conta como fora com mais de 10% das leituras fora da faixa aceitável. Não volte a usar a média do lote, que cancela desvios opostos.
- Score e risco são sinais independentes. Não force um a concordar com o outro.
- Se a predição falhar no upload, o lote termina `COMPLETED` com `risk_prediction` nulo; o score não depende do ML.

| Sensor | Ideal | Aceitável | Limite físico de entrada |
|---|---|---|---|
| Temperatura (°C) | 24-26 | 20-30 | 20-45 |
| pH | 6,8-7,2 | 6,5-7,5 | 4-9 |
| Oxigênio dissolvido (%) | 80-95 | 70-100 | 0-100 |
| Pressão (bar) | 4,8-5,5 | 4,5-6,0 | 0-10 |
| Agitador (RPM) | 240-280 | 200-300 | 0-500 |

**Transparência** (`.specs/compliance.md`)
- O dashboard sempre mostra o disclaimer completo e a confiança da predição. A decisão final é da Supervisão/Coordenação; o sistema não recomenda descarte por conta própria.
- A API devolve o mesmo texto no campo `disclaimer` do upload, de `/compliance`, `/prediction` e `/predict` (`DISCLAIMER` em `backend/schemas/batch.py`).
- Não há logs de auditoria: não os descreva como existentes.

**Contrato com o Root-Spector**
- O projeto irmão lê este banco em modo somente leitura: tabelas `batches` e `sensor_readings`, lotes com `status='COMPLETED'` e `compliance_score` não nulo. Renomear tabela, coluna, status ou classe de risco quebra a integração.
- Ele repete os limites 80 e 45 em `config/regras_bioprocesso.yaml`: mudança aqui precisa ser feita lá também. As faixas de sensor de lá são calibradas à parte e diferem das daqui de propósito.

## Design system (`frontend/DESIGN.md`)

Quem usa está no piso de produção. A linguagem visual é a mesma do Root-Spector; só a logo é própria.

- **Só tokens.** Cores, tipografia, alturas, raios e sombras ficam em `src/styles/tokens.css`; o resto usa `var(--token)`. Cor nova é token novo.
- **Superfície clara e neutra**, `color-scheme: light`, sem seguir o tema do sistema. `.on-dark` e `--accent-art` são reservados à marca.
- **Roxo cheio (`--accent`) só no botão primário**, um por tela, nunca em área grande.
- **Semáforo pastel**: fundo, borda e texto da mesma família (`--ok-*`, `--warn-*`, `--critical-*`, `--neutral-*`). Os tons `--*-strong` são para preenchimentos sólidos, como círculo e ponto, nunca para texto. O estado nunca depende só da cor: badges têm um ponto em `::before`.
- **`getStatusTone()` e `getRiskTone()`** (`Dashboard.tsx`) são o mapeamento de classificação e risco para tom. Valor novo da API entra ali, não em cada componente.
- **Tipografia:** Inter (`--font-sans`) em corpo e títulos; JetBrains Mono (`--font-mono`) em rótulos curtos em caixa alta, badges, IDs e unidades. Nunca defina `font-family` inline.
- **Blocos:** `--paper-raised`, borda `--line`, `--radius` e `--shadow`, sem redefinir valores.
- **Acessibilidade:** nenhum controle interativo abaixo de 48px (`--control-height`). `--field-height` (52px) existe nos tokens, mas nenhum CSS o usa hoje.

## Convenções

- Documentação, issues, PRs, commits e comentários em português brasileiro (`.specs/localizacao.md`).
- Conventional Commits: `tipo(escopo): descrição`, imperativo, minúsculas, sem ponto final, até 72 caracteres.
- GitFlow (`.specs/gitflow.md`): branches `feature/`, `bugfix/`, `chore/`, `docs/` partem de `develop` e voltam por PR para `develop`; `main` recebe apenas `develop`, `release/*` e `hotfix/*`. Nada de commit direto em `main` ou `develop`.
- O CI de testes só roda em PR ou push para `develop`, e ignora mudanças restritas a `docs/`, `.specs/` e `*.md` da raiz. PR para `main` roda apenas lint. O E2E é manual.
- O CD dispara apenas com tags `v*`.
- As evidências do curso SCTEC (`docs/prompts/`, `docs/m07-saida-incorreta-ia.md`, `docs/consideracao-sobre-IAs.md`, `.specs/gitflow.md`, `scripts/project-planning/`, `backend/scripts/`) devem permanecer versionadas. Não as apague, mova nem reescreva.
- PRs seguem `.github/pull_request_template.md`.
