# Compliance e Governança de Dados - BiotecPredict

Diretrizes de conformidade, rastreabilidade e qualidade de dados do BiotecPredict.
Este arquivo fornece contexto permanente ao agente Kiro sobre as regras de compliance do projeto.

---

## Disclaimer Obrigatório

**Toda análise do sistema deve incluir o disclaimer:**

> "Esta análise é baseada em dados históricos de manufatura. Não constitui recomendação de ação. A decisão final sobre ações corretivas é sempre da Supervisão/Coordenação."

- O disclaimer deve aparecer em **toda predição gerada pelo modelo ML**
- Deve estar visível no dashboard em todas as páginas de análise
- Nunca omitir ou encurtar o disclaimer em respostas da API

> **Situação atual:** o dashboard exibe o disclaimer completo, e a API o devolve no campo `disclaimer` do upload, de `/compliance/{id}`, de `/prediction/{id}` e de `/predict`. As rotas de consulta simples (`/batches`, `/batch/{id}`) não o incluem.

---

## Fontes de Dados — Conformidade de Uso

| Fonte | Tipo de uso permitido | Restrições |
|---|---|---|
| **Kaggle Dataset** | Dados públicos para uso educativo e pesquisa | Respeitar licença do dataset; não redistribuir dados brutos |
| **Sensores Industriais** | Dados de processo para análise | Dados anonimizados; sem informações de identificação pessoal |

**Regras de coleta:**
- Dados são coletados apenas para processamento interno
- Não redistribuir dados brutos de fontes externas
- Manter rastreabilidade de origem dos dados

---

## Rastreabilidade das Fontes

Cada dado persistido no banco deve ter rastreabilidade de origem:

| Campo | Tabela | Fonte |
|---|---|---|
| `temperature`, `ph`, `dissolved_oxygen`, `pressure`, `agitator_speed` | `sensor_readings` | CSV Upload |
| `compliance_score` | `batches` | Cálculo determinístico (ComplianceService) |
| `risk_prediction` | `batches` | RandomForestClassifier (MLService) |
| `upload_date`, `status` | `batches` | Sistema (timestamp automático) |

> Não existe tabela `prediction` separada. O resultado do ML é persistido diretamente no campo `risk_prediction` da tabela `batches`, calculado durante o processamento do upload.

---

## Política de Retenção de Dados

Os lotes e as leituras ficam guardados até que o arquivo do banco seja apagado. Não há prazo de expiração nem limpeza automática: o uso é local, com dados sintéticos. Um prazo de retenção só passa a ser necessário com dados reais de produção e está na Fase 5 do roadmap do README.

---

## Qualidade dos Dados — Regras de Validação

### Indicadores de Sensores (ranges esperados)

| Indicador | Range válido | Ação se fora do range |
|---|---|---|
| Temperature | 20 a 45 °C | Aviso na resposta; não persistir |
| pH | 4.0 a 9.0 | Aviso na resposta; não persistir |
| Dissolved Oxygen | 0 a 100 % | Aviso na resposta; não persistir |
| Pressure | 0 a 10 bar | Aviso na resposta; não persistir |
| Agitator Speed | 0 a 500 RPM | Aviso na resposta; não persistir |

### Regra de mínimo de dados
- Um batch é aceito com **1 ou mais** leituras de sensores válidas — não há mínimo de linhas
- A única exigência é que reste ao menos 1 linha válida após a validação de ranges (`DataValidator`); um CSV sem nenhuma linha válida é rejeitado

---

## Auditoria e Monitoramento

### Registros mantidos
- Lote aceito: data de envio, score, risco e todas as leituras válidas, no banco
- Falha inesperada no upload ou na predição, no log do servidor

### Fora desta versão
Trilha de auditoria (quem enviou, arquivos rejeitados, latência). Depende de autenticação e está na Fase 5 do roadmap do README.

### Avisos de processamento

Avisos e resultados de processamento são retornados diretamente na resposta da API (campos `rows_read`, `rows_discarded` e `warnings`). Não há geração de arquivos de relatório em disco — a pasta `backend/reports/` foi removida do projeto.

---

## Segurança

- `DATABASE_URL` nunca no código — sempre via variável de ambiente
- Arquivo `.env` no `.gitignore` — nunca versionado
- Banco SQLite local não versionado (arquivo .db no .gitignore)
- Logs não devem conter dados sensíveis

---

## Contexto para o Agente Kiro

Ao trabalhar neste projeto:

1. **Sempre incluir o disclaimer** em predições geradas pelo modelo ML
2. **Validar ranges** antes de persistir dados de sensores no banco
3. **Nunca expor** chaves de API, senhas ou tokens em código ou logs
4. **Transparência obrigatória** — o campo `confidence_score` deve sempre refletir a confiança da predição; o frontend deve exibir essa informação ao usuário
5. **Rastreabilidade** — nunca descrever como existente um registro que o sistema não faz

---

**Versão**: 0.2.0  
**Data**: Dezembro de 2026  
**Status**: ✅ Compliance Definido