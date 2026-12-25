# Requisitos - BiotecPredict

## 📋 Resumo Executivo

Este documento especifica os requisitos funcionais e não-funcionais para a Plataforma de Manufatura Preditiva BiotecPredict.

---

## 🎯 Requisitos Funcionais

### Upload e Processamento de Dados (3 requisitos)

1. **Upload de Arquivo CSV** ✅
   - Usuários podem fazer upload de arquivos CSV com dados de batches
   - Validação de formato e estrutura
   - Feedback de erro em caso de arquivo inválido
   - Um arquivo por envio, com limite de 10 MB

2. **Processamento de Batch** ✅
   - Backend processa dados do CSV
   - Descarte de leituras fora do limite físico, informado na resposta
   - Detecção, sem remoção, de outliers estatísticos
   - Persistência em SQLite

3. **Persistência de Dados** ✅
   - Armazenamento de batches em SQLite
   - Histórico completo de dados

---

### Cálculo de Compliance Score (2 requisitos)

4. **Manufacturing Compliance Score** ✅
   - Cálculo baseado em regras determinísticas
   - Score 0-100
   - Classificação: ACCEPTABLE (≥80), WARNING (≥45 e <80), CRITICAL (<45)
   - Faixas por variável centralizadas em `backend/sensors.py`
   - Nota: threshold de WARNING ajustado de 60 para 45 após correção de penalidade dupla no cálculo original (ver `docs/prompts/03-refatoracao.md` — Refatoração 3)

5. **Validação de Especificações** ✅
   - Verificação de ranges esperados
   - Detecção de desvios
   - Métricas por sensor e leituras anômalas em `GET /api/v1/compliance/{batch_id}`

---

### Machine Learning e Predição (2 requisitos)

6. **Predição de Risco com ML** ✅
   - Modelo RandomForestClassifier treinado em memória com as 32 combinações de sensores dentro e fora da faixa
   - Features: Temperature, pH, Dissolved Oxygen, Pressure, Agitator Speed (indicação de mais de 10% das leituras fora da faixa aceitável)
   - Output: LOW_RISK (0 params fora da faixa aceitável), MEDIUM_RISK (1-2), HIGH_RISK (3+)
   - Fronteira de classificação alinhada com as faixas aceitáveis do ComplianceService

7. **Inferência em Tempo de Processamento** ✅
   - Predição automática ao processar batch (dentro do BatchService)
   - Latência < 1 segundo em lotes de até 10.000 leituras
   - Resultado persistido no campo `risk_prediction` da tabela `batches`

---

### Dashboard e Visualização (2 requisitos)

8. **Dashboard Analítico** ✅
   - Visualização de KPIs de qualidade
   - Média, faixas e alerta de desvio por sensor
   - Exibição de compliance score
   - Exibição de predição de risco

9. **Tabela de Batches** ✅
   - Listagem de todos os batches processados
   - Filtros por data e score
   - Detalhes de qualquer lote: score, risco e sensores
   - Paginação de 10 lotes por página

---

### API REST (2 requisitos)

10. **Endpoints de Upload** ✅
    - POST /api/v1/upload - Upload de arquivo CSV
    - Validação de arquivo
    - Retorno do lote, leituras lidas e descartadas e avisos

11. **Endpoints de Consulta** ✅
    - GET /api/v1/batches - Listar lotes, com `skip` e `limit` (retorna `List[BatchResponse]`)
    - GET /api/v1/batch/{id} - Detalhes do batch (id é INTEGER)
    - GET /api/v1/batch/{id}/sensors - Leituras de sensores do batch
    - GET /api/v1/compliance/{batch_id} - Score de conformidade (0-100 + classification)
    - GET /api/v1/prediction/{batch_id} - Predição de risco (risk_prediction + confidence_score)
    - POST /api/v1/predict - Predição direta de risco sem batch
    - GET /api/v1/model/info - Informações do modelo RandomForest
    - GET /health - Health check da API

---

### Testes Automatizados (1 requisito)

12. **Testes Automatizados** ✅
    - **Backend:** 188 testes pytest (unidade, serviços, repositórios, banco, API e fixtures CSV), com 96% de cobertura
    - **Frontend:** 23 testes Vitest, com 83% de cobertura, e 17 testes E2E Cypress
    - Fixtures CSV compartilhadas em `backend/tests/fixtures/csv/`, organizadas por propósito: `control/` (comportamento correto), `bugs/` (regressão dos bugs de cálculo corrigidos), `rejected/` (HTTP 400 esperado), `performance/` (teste de carga) — ver `tests/fixtures/csv/README.md`
    - Coleção Postman em `docs/postman/BiotecPredict.postman_collection.json` (testes automatizados em cada request)
    - Cobertura mínima: 70%

---

### CSVProcessor com Mapeamento de Colunas (1 requisito)

13. **Flexibilidade de Formato CSV** ✅
    - `CSVProcessor` aceita variações de nomes de coluna (maiúsculas, espaços, underscores, aliases)
    - Mapeamento automático: `"Dissolved Oxygen"` → `dissolved_oxygen`, `"Agitator Speed"` → `agitator_speed`, etc.
    - Aceita UTF-8 com ou sem BOM, cp1252 e o formato do Excel em português
    - Erro com a lista de colunas obrigatórias ausentes

---

## 📋 Requisitos Não-Funcionais

### Performance (3 requisitos)

14. **Tempo de Resposta** ✅ (lotes de até 10.000 leituras)
    - Upload e processamento: < 5 segundos
    - Consulta de batch: < 500ms
    - Predição: < 1 segundo
    - Dashboard: < 2 segundos
    - Arquivos maiores são aceitos e demoram mais: cerca de 9 segundos para 320.000 leituras (8,5 MB)

15. **Escalabilidade** (parcial)
    - API sem estado em memória, exceto o modelo treinado
    - SQLite atende ao uso local; múltiplas instâncias exigiriam outro banco
    - Meta de 100 usuários simultâneos ainda não medida

16. **Disponibilidade** (parcial)
    - Containers com health check e reinício automático
    - Backup manual (ver `.specs/deploy.md`); backup automático não implementado

---

### Segurança (3 requisitos)

17. **Criptografia de Dados** (futuro)
    - Não implementada: a versão atual é de uso local, sem senhas nem dados pessoais
    - HTTPS é pré-requisito para expor a aplicação à internet

18. **Validação de Entrada** ✅
    - Validação rigorosa de tipos
    - Proteção contra SQL Injection
    - Rejeição de NaN, infinito e valores fora do limite físico

19. **Controle de Acesso** (futuro)
    - Autenticação e rate limiting não implementados
    - Interface e API ficam acessíveis apenas em localhost

---

### Manutenibilidade (2 requisitos)

20. **Clean Architecture** ✅
    - Separação de responsabilidades
    - Modularidade
    - Código testável

21. **Documentação** ✅
    - Docstrings curtas onde o nome não basta
    - README completo
    - API documentada (Swagger)
    - Guias de desenvolvimento

---

## ✅ Critérios de Aceitação

### Por Área

**Upload e Processamento**
- ✅ Upload de CSV funciona
- ✅ Validação de dados funciona
- ✅ Dados persistem no banco

**Compliance Score**
- ✅ Score calculado corretamente
- ✅ Classificação correta (ACCEPTABLE/WARNING/CRITICAL)
- ✅ Regras aplicadas corretamente

**Machine Learning**
- ✅ Modelo reproduz a regra de risco em todas as 32 combinações
- ✅ Predição executada no próprio upload
- ✅ Features corretas utilizadas

**Dashboard**
- ✅ Visualização de KPIs
- ✅ Cards de sensores renderizam corretamente
- ✅ Filtros funcionam
- ✅ Detalhes de qualquer lote do histórico

**API**
- ✅ Todos os endpoints funcionam
- ✅ Respostas em JSON válido
- ✅ Tratamento de erros correto

**Testes**
- ✅ 188 testes pytest, 23 Vitest e 17 Cypress passando
- ✅ Cobertura ≥ 70%
- ✅ Coleção Postman com testes para todos os endpoints
- ✅ Fixtures CSV cobrindo casos válidos, warning, critical e inválidos

**CSVProcessor**
- ✅ Aceita variações de nomes de coluna
- ✅ Erro claro quando colunas obrigatórias não são encontradas

---

**Versão**: 0.4.0  
**Data**: Dezembro de 2026  
**Status**: 13 requisitos funcionais implementados e testados; não funcionais com pendências indicadas
