# Cenários de Uso — BiotecPredict

Três cenários completos: upload do CSV, compliance score e predição de risco. As respostas abaixo foram obtidas executando a API com as fixtures do repositório; apenas `id` e `upload_date` variam.

**Pré-requisito:** sistema no ar. Os exemplos usam a porta 8001 (desenvolvimento). Com Docker, troque por 8000.

```bash
# A partir da raiz do repositório
python -m uvicorn backend.main:app --reload --port 8001
```

---

## Cenário 1 — Processo dentro do padrão

> **Contexto:** A equipe conclui um lote com todas as variáveis dentro da faixa ideal.

**Arquivo:** `backend/tests/fixtures/csv/control/valid_ideal.csv` (10 leituras; primeiras 5 abaixo)

```csv
temperature,ph,dissolved_oxygen,pressure,agitator_speed
25.0,7.0,85.0,5.0,260
25.2,7.1,87.0,5.1,255
24.8,6.9,86.0,4.9,258
25.5,7.2,88.0,5.2,262
24.6,7.0,84.0,5.0,250
```

### Passo 1 — Upload

```bash
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@backend/tests/fixtures/csv/control/valid_ideal.csv"
```

**Resposta (HTTP 200):**

```json
{
  "id": 1,
  "upload_date": "2026-12-24T14:31:10.245000Z",
  "status": "COMPLETED",
  "compliance_score": 97.0,
  "risk_prediction": "LOW_RISK",
  "rows_read": 10,
  "rows_discarded": 0,
  "warnings": [],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

### Passo 2 — Compliance Score

```bash
curl http://localhost:8001/api/v1/compliance/1
```

**Resposta (HTTP 200), com um dos cinco sensores:**

```json
{
  "batch_id": 1,
  "compliance_score": 97.0,
  "classification": "ACCEPTABLE",
  "sensor_metrics": {
    "temperature": {
      "average": 25.01,
      "min": 24.6,
      "max": 25.5,
      "ideal_min": 24.0,
      "ideal_max": 26.0,
      "acceptable_min": 20.0,
      "acceptable_max": 30.0,
      "count": 10,
      "out_of_range": 0,
      "exceeds_tolerance": false
    }
  },
  "anomalous_readings": {
    "total_readings": 10,
    "readings_with_anomaly": 0,
    "by_sensor": {}
  },
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** score 97.0, ACCEPTABLE. Todas as leituras estão na faixa ideal, portanto a nota de cada uma fica entre 90 e 100.

### Passo 3 — Predição de risco

```bash
curl http://localhost:8001/api/v1/prediction/1
```

**Resposta (HTTP 200):**

```json
{
  "batch_id": 1,
  "risk_prediction": "LOW_RISK",
  "confidence_score": 1.0,
  "interpretation": "Processo dentro dos parâmetros esperados. Nenhuma ação imediata necessária.",
  "recommendations": [
    "Manter monitoramento contínuo",
    "Prosseguir com processo conforme planejado"
  ],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** LOW_RISK. Nenhum sensor ultrapassa a tolerância de 10%.

### Resultado

| Variável | Média | Faixa aceitável | Leituras fora | Situação para o risco |
|---|---|---|---|---|
| Temperatura | 25.01 °C | 20–30 °C | 0 de 10 | Dentro |
| pH | 7.03 | 6,5–7,5 | 0 de 10 | Dentro |
| Oxigênio dissolvido | 86.05 % | 70–100 % | 0 de 10 | Dentro |
| Pressão | 5.06 bar | 4,5–6,0 bar | 0 de 10 | Dentro |
| Velocidade do agitador | 258.7 RPM | 200–300 RPM | 0 de 10 | Dentro |

---

## Cenário 2 — Processo fora do padrão

> **Contexto:** Todas as variáveis saem da faixa aceitável durante o lote inteiro.

**Arquivo:** `backend/tests/fixtures/csv/bugs/critical_zone.csv` (5 leituras)

```csv
temperature,ph,dissolved_oxygen,pressure,agitator_speed
32.0,7.6,65.0,6.2,310
33.0,7.7,63.0,6.5,315
32.5,7.8,64.0,6.3,312
31.5,7.6,62.0,6.4,320
32.0,7.9,65.0,6.2,310
```

### Passo 1 — Upload

```bash
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@backend/tests/fixtures/csv/bugs/critical_zone.csv"
```

**Resposta (HTTP 200):**

```json
{
  "id": 2,
  "upload_date": "2026-12-24T14:32:10.245000Z",
  "status": "COMPLETED",
  "compliance_score": 0.0,
  "risk_prediction": "HIGH_RISK",
  "rows_read": 5,
  "rows_discarded": 0,
  "warnings": [],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

### Passo 2 — Compliance Score

```bash
curl http://localhost:8001/api/v1/compliance/2
```

**Resposta (HTTP 200), com um dos cinco sensores:**

```json
{
  "batch_id": 2,
  "compliance_score": 0.0,
  "classification": "CRITICAL",
  "sensor_metrics": {
    "temperature": {
      "average": 32.2,
      "min": 31.5,
      "max": 33.0,
      "ideal_min": 24.0,
      "ideal_max": 26.0,
      "acceptable_min": 20.0,
      "acceptable_max": 30.0,
      "count": 5,
      "out_of_range": 5,
      "exceeds_tolerance": true
    }
  },
  "anomalous_readings": {
    "total_readings": 5,
    "readings_with_anomaly": 5,
    "by_sensor": {
      "temperature": 5,
      "ph": 5,
      "dissolved_oxygen": 5,
      "pressure": 5,
      "agitator_speed": 5
    }
  },
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** score 0.0, CRITICAL. Todas as leituras estão fora da faixa aceitável e recebem nota 0. O lote deve ser levado à Supervisão, que decide a ação.

### Passo 3 — Predição de risco

```bash
curl http://localhost:8001/api/v1/prediction/2
```

**Resposta (HTTP 200):**

```json
{
  "batch_id": 2,
  "risk_prediction": "HIGH_RISK",
  "confidence_score": 1.0,
  "interpretation": "Risco significativo de falha de processo. Intervenção recomendada.",
  "recommendations": [
    "Intervenção imediata recomendada",
    "Revisar todos os parâmetros de processo",
    "Considerar interromper e re-calibrar",
    "Alertar supervisor de qualidade"
  ],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** HIGH_RISK. Os 5 sensores ultrapassam a tolerância de 10%.

### Resultado

| Variável | Média | Faixa aceitável | Leituras fora | Situação para o risco |
|---|---|---|---|---|
| Temperatura | 32.2 °C | 20–30 °C | 5 de 5 | Fora |
| pH | 7.72 | 6,5–7,5 | 5 de 5 | Fora |
| Oxigênio dissolvido | 63.8 % | 70–100 % | 5 de 5 | Fora |
| Pressão | 6.32 bar | 4,5–6,0 bar | 5 de 5 | Fora |
| Velocidade do agitador | 313.4 RPM | 200–300 RPM | 5 de 5 | Fora |

---

## Cenário 3 — Desvio parcial

> **Contexto:** Temperatura e pH saem da faixa aceitável em parte do lote; os outros três sensores permanecem normais.

**Arquivo:** `backend/tests/fixtures/csv/control/batch_sensor_medium_risk.csv` (100 leituras; primeiras 5 abaixo)

```csv
temperature,ph,dissolved_oxygen,pressure,agitator_speed
27.90,7.326,81.66,5.068,250.6
27.99,7.365,82.95,5.204,260.0
28.30,7.327,80.13,5.186,262.1
28.41,7.243,80.33,5.011,254.3
28.41,7.334,84.04,5.036,260.5
```

### Passo 1 — Upload

```bash
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@backend/tests/fixtures/csv/control/batch_sensor_medium_risk.csv"
```

**Resposta (HTTP 200):**

```json
{
  "id": 3,
  "upload_date": "2026-12-24T14:33:10.245000Z",
  "status": "COMPLETED",
  "compliance_score": 63.91,
  "risk_prediction": "MEDIUM_RISK",
  "rows_read": 100,
  "rows_discarded": 0,
  "warnings": [
    "12 leituras estatisticamente destoantes, mantidas no lote"
  ],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

### Passo 2 — Compliance Score

```bash
curl http://localhost:8001/api/v1/compliance/3
```

**Resposta (HTTP 200), com um dos cinco sensores:**

```json
{
  "batch_id": 3,
  "compliance_score": 63.91,
  "classification": "WARNING",
  "sensor_metrics": {
    "temperature": {
      "average": 31.51,
      "min": 27.9,
      "max": 35.0,
      "ideal_min": 24.0,
      "ideal_max": 26.0,
      "acceptable_min": 20.0,
      "acceptable_max": 30.0,
      "count": 100,
      "out_of_range": 73,
      "exceeds_tolerance": true
    }
  },
  "anomalous_readings": {
    "total_readings": 100,
    "readings_with_anomaly": 80,
    "by_sensor": {
      "temperature": 73,
      "ph": 78
    }
  },
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** score 63.91, WARNING. Os três sensores normais elevam a média, e os dois com desvio a reduzem.

### Passo 3 — Predição de risco

```bash
curl http://localhost:8001/api/v1/prediction/3
```

**Resposta (HTTP 200):**

```json
{
  "batch_id": 3,
  "risk_prediction": "MEDIUM_RISK",
  "confidence_score": 1.0,
  "interpretation": "Desvios moderados detectados. Recomenda-se acompanhamento próximo.",
  "recommendations": [
    "Aumentar frequência de leituras",
    "Investigar causa dos desvios",
    "Considerar ajuste de parâmetros"
  ],
  "disclaimer": "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."
}
```

> **Interpretação:** MEDIUM_RISK. Temperatura (73 de 100 leituras) e pH (78 de 100) ultrapassam a tolerância de 10%.

### Resultado

| Variável | Média | Faixa aceitável | Leituras fora | Situação para o risco |
|---|---|---|---|---|
| Temperatura | 31.51 °C | 20–30 °C | 73 de 100 | Fora |
| pH | 7.75 | 6,5–7,5 | 78 de 100 | Fora |
| Oxigênio dissolvido | 82.03 % | 70–100 % | 0 de 100 | Dentro |
| Pressão | 5.1 bar | 4,5–6,0 bar | 0 de 100 | Dentro |
| Velocidade do agitador | 258.34 RPM | 200–300 RPM | 0 de 100 | Dentro |

---

## Comparativo

| Aspecto | Cenário 1 | Cenário 2 | Cenário 3 |
|---|---|---|---|
| **Arquivo** | `valid_ideal.csv` | `critical_zone.csv` | `batch_sensor_medium_risk.csv` |
| **Sensores acima da tolerância** | 0 | 5 | 2 |
| **Compliance Score** | 97.0 | 0.0 | 63.91 |
| **Classificação** | ACCEPTABLE | CRITICAL | WARNING |
| **Risco** | LOW_RISK | HIGH_RISK | MEDIUM_RISK |

> **Confiança:** fica perto de 100% nos três casos, porque o modelo reproduz uma regra exata. Não é a probabilidade de o lote falhar. Ver `docs/analise-resultados.md`, seção 4.

> **Decisão:** a análise não constitui recomendação de ação. A decisão final é sempre da Supervisão/Coordenação.

---

## Upload rejeitado

> **Contexto:** nenhuma leitura do arquivo é fisicamente possível. Se ao menos uma fosse válida, o lote seria aceito e as demais seriam descartadas com aviso.

```bash
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@backend/tests/fixtures/csv/rejected/invalid_out_of_range.csv"
```

**Resposta (HTTP 400):**

```json
{
  "detail": "Nenhuma linha válida após validação"
}
```

Nada é gravado no banco.

---

## Como executar com Postman

1. Importe `docs/postman/BiotecPredict.postman_collection.json`
2. Defina `base_url` como `http://localhost:8001` (desenvolvimento) ou `http://localhost:8000` (Docker)
3. Execute o upload e, em seguida, as consultas de compliance e predição

## Como executar com pytest

```bash
cd backend
pytest tests/pytest/integration/
```

`test_fixtures_csv.py` confere score, classificação e risco de cada fixture.

---

**Data:** Dezembro de 2026
**Resultados de todas as fixtures:** `backend/tests/fixtures/csv/README.md`

> **Simulação para análise de causa raiz:** os lotes simulados com causa física plausível ficam em
> [`datasets/simulacao_causa_raiz/README.md`](../datasets/simulacao_causa_raiz/README.md).
