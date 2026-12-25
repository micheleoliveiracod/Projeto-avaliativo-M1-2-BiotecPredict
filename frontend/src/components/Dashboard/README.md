# Dashboard

Indicadores de um lote e histórico de lotes. Por padrão, mostra o lote concluído mais recente.

## Uso

```tsx
import Dashboard from '../../components/Dashboard/Dashboard'

<Dashboard refreshInterval={30000} />
```

| Prop | Tipo | Padrão | Descrição |
|---|---|---|---|
| `refreshInterval` | `number` | `30000` | Intervalo de atualização, em milissegundos |

## O que exibe

- **Compliance Score:** valor e classificação (`ACCEPTABLE`, `WARNING`, `CRITICAL`)
- **Predição de Risco:** classe e confiança. A confiança não é a probabilidade de o lote falhar
- **Sensores:** média, faixas ideal e aceitável. O card fica vermelho quando mais de 10% das leituras saem da faixa aceitável
- **Histórico:** 10 lotes por página, com filtros por score e período. "Ver detalhes" troca o lote em exibição; "Ver lote mais recente" volta ao padrão
- **Disclaimer:** sempre visível

## Dados

`dashboardApi.ts` faz as consultas:

| Rota | Uso |
|---|---|
| `GET /api/v1/batches?skip=&limit=500` | Histórico completo, em blocos |
| `GET /api/v1/compliance/{id}` | Score, classificação, métricas e faixas dos sensores |
| `GET /api/v1/prediction/{id}` | Risco e confiança |

As faixas dos sensores vêm da API. Os limites 80 e 45 se repetem em `classifyComplianceScore`, para colorir o histórico.

## Erros

Se a atualização falhar, os indicadores são ocultados, o histórico já carregado permanece e aparece o botão "Tentar Novamente". Se só um indicador falhar, o outro continua visível.

## Testes

```bash
npx vitest run src/components/Dashboard
```
