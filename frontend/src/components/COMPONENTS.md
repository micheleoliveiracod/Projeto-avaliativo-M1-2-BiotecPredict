# Componentes do Frontend

React 18 com TypeScript. As cores, tipografia e medidas vêm de `src/styles/tokens.css`; as regras visuais estão em [`frontend/DESIGN.md`](../../DESIGN.md).

| Componente | Arquivo | Responsabilidade |
|---|---|---|
| `Layout` | `Layout/Layout.tsx` | Navegação, conteúdo da página e rodapé |
| `Navigation` | `Layout/Navigation.tsx` | Links para Upload (`/`) e Dashboard (`/dashboard`) |
| `Masthead` | `Masthead/Masthead.tsx` | Faixa com a marca no topo das páginas |
| `UploadCard` | `UploadCard/UploadCard.tsx` | Envio de um CSV por clique ou arrastar e soltar ([README](UploadCard/README.md)) |
| `Dashboard` | `Dashboard/Dashboard.tsx` | Indicadores do último lote ou do escolhido, sensores e histórico ([README](Dashboard/README.md)) |

`SensorCard` e `FilterSelect` são partes internas de `Dashboard.tsx`.

## Páginas

| Rota | Página | Comportamento |
|---|---|---|
| `/` | `pages/Upload/Upload.tsx` | Após o envio, abre o dashboard em 1,5 s. Com leituras descartadas, permanece na página para o aviso ser lido |
| `/dashboard` | `pages/Dashboard/Dashboard.tsx` | Exibe o `Dashboard` |

## Acesso à API

`Dashboard/dashboardApi.ts` concentra as consultas e `UploadCard.tsx` faz o envio. Ambos usam `fetch` em `/api/v1/...`, na mesma origem: o proxy do Vite ou o nginx repassam ao backend.

## Acessibilidade

- Controles interativos com pelo menos 48px de altura
- Área de upload acionável por teclado (Enter ou Espaço)
- Mensagens com `role="alert"` ou `role="status"`
- O estado nunca depende só da cor
