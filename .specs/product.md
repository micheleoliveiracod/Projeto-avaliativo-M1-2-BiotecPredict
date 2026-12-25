# Produto: BiotecPredict - Plataforma de Manufatura Preditiva

## Visão do Produto

Aplicação web de uso local que avalia processos de manufatura biofarmacêutica utilizando dados industriais de sensores e machine learning. O sistema calcula um Manufacturing Compliance Score baseado em regras determinísticas e prevê riscos de desvios de processo, auxiliando operadores na tomada de decisão.

> ⚠️ O produto **não substitui a supervisão humana**. As análises são informativas e baseadas em dados históricos. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação.

---

## Problema

Operadores de manufatura biofarmacêutica enfrentam:

- Dificuldade em monitorar múltiplas variáveis de processo simultaneamente
- Falta de alertas automáticos para desvios de especificação
- Análise manual demorada de dados de sensores
- Impossibilidade de prever falhas antes que ocorram
- Falta de rastreabilidade completa de decisões

---

## Solução

Uma plataforma que:

- Consolida dados de múltiplos sensores industriais
- Aplica regras determinísticas para cálculo de compliance score
- Utiliza machine learning para predição de risco
- Sinaliza desvios por sensor no dashboard
- Fornece dashboard intuitivo com visualizações
- Mantém o histórico de lotes e leituras, com os detalhes de cada lote

---

## Público-Alvo

- Operadores de manufatura biofarmacêutica
- Supervisores de qualidade
- Engenheiros de processo
- Cientistas de dados em indústria farmacêutica

---

## Objetivos

- Avaliar lotes de manufatura a partir dos dados de sensores
- Detectar desvios de especificação automaticamente
- Prever riscos de falha de processo
- Reduzir tempo de análise de dados
- Melhorar a rastreabilidade dos lotes

---

## Escopo Inicial (MVP)

**Dentro do escopo:**
- Upload de dados CSV com variáveis de processo
- Processamento em lote de batches industriais
- Cálculo de Manufacturing Compliance Score (0-100)
- Predição de risco com RandomForestClassifier
- Dashboard com visualizações de KPIs
- API REST para integração
- Histórico de lotes e leituras
- Validação de qualidade dos dados no próprio upload

**Fora do escopo (por ora):**
- Dados em tempo real (apenas batch)
- Integração com sistemas SCADA
- Alertas por email/SMS
- Análise de anomalias avançada
- Modelos de forecasting temporal

---

## Variáveis Monitoradas

| Variável | Unidade | Descrição |
|---|---|---|
| **Temperature** | °C | Temperatura do biorreator |
| **pH** | - | Potencial hidrogeniônico |
| **Dissolved Oxygen** | % | Oxigênio dissolvido |
| **Pressure** | bar | Pressão do sistema |
| **Agitator Speed** | RPM | Velocidade do agitador |

---

## Manufacturing Compliance Score

O score é calculado com base em regras determinísticas que avaliam cada variável contra especificações esperadas.

| Score | Classificação | Ação |
|---|---|---|
| 80 – 100 | ACCEPTABLE | Processo conforme |
| 45 – 79,99 | WARNING | Atenção necessária |
| 0 – 44,99 | CRITICAL | Intervenção imediata |

---

## Predição de Risco (ML)

Modelo RandomForestClassifier treinado com as 32 combinações possíveis de sensores dentro e fora da faixa. Um sensor conta como fora quando mais de 10% das suas leituras saem da faixa aceitável.

| Predição | Significado |
|---|---|
| **LOW_RISK** | Nenhum sensor fora: processo dentro dos parâmetros esperados |
| **MEDIUM_RISK** | 1 ou 2 sensores fora: desvios moderados |
| **HIGH_RISK** | 3 ou mais sensores fora: risco significativo |

Score e risco são sinais independentes e podem divergir.

---

## Validação e Qualidade de Dados

A validação de qualidade dos dados acontece no próprio pipeline de upload (`backend/processors/`),
sem scripts ou relatórios em disco separados:

- **`DataValidator`** — valida ranges físicos de cada sensor; descarta leituras fora do range e mantém as demais
- **`DataCleaner`** — detecta (sem remover) leituras estatisticamente
  destoantes por z-score, reportadas como aviso no retorno do upload
- **`ComplianceService.detect_anomalous_readings()`** — reporta quantas leituras e quais sensores
  romperam a faixa aceitável, exposto em `GET /api/v1/compliance/{batch_id}`

Não há scripts `validate_data.py`/`validate_compliance.py` nem pasta `backend/reports/` — avisos e
resultados de validação são retornados diretamente na resposta da API (ver `.specs/compliance.md`).

---

## Saída Esperada por Batch

Para cada batch processado, o sistema retorna:

- ID do batch e data de upload
- Dados de sensores processados
- Manufacturing Compliance Score (0-100) com classificação
- Predição de risco (LOW/MEDIUM/HIGH) com confiança
- Leituras lidas e descartadas, com avisos

---

## Fonte de Dados

Os dados do projeto são sintéticos, gerados com base nas variáveis de um dataset público.

**Dataset de referência:** [Big Data – Biopharmaceutical Manufacturing (Kaggle)](https://www.kaggle.com/datasets/stephengoldie/big-databiopharmaceutical-manufacturing)

- Variáveis industriais de processo
- Dados de sensores de biorreatores
- Dados de batches industriais
- Falhas de processo históricos
- Informações temporais (time-series)

---

## Evoluções Futuras (Fora do MVP)

- Integração com sistemas SCADA em tempo real
- Detecção de anomalias com Isolation Forest
- Forecasting temporal com ARIMA/Prophet
- Modelos avançados (XGBoost, Neural Networks)
- Alertas automáticos por email/SMS
- Análise de causa raiz de falhas: já atendida pelo projeto complementar Root-Spector
- Otimização de parâmetros de processo

---

**Versão**: 0.2.0  
**Data**: Dezembro de 2026  
**Status**: ✅ Produto Definido
