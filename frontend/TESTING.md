# Testes do Frontend

## Testes unitários (Vitest)

23 testes, em `Dashboard.test.tsx` e `UploadCard.test.tsx`, com a API simulada.

```bash
npx vitest run                               # suíte completa
npx vitest run src/components/UploadCard     # um componente
npm run test:coverage -- --run               # com cobertura
```

Cobertura de linhas: 83,8% no total; `Dashboard.tsx` 95,6% e `UploadCard.tsx` 90,2% (dezembro de 2026).

## Testes E2E (Cypress)

17 testes, em `cypress/e2e/`. Exigem o frontend em `http://localhost:3000` e o backend na porta 8001. O teste de upload grava um lote real no banco em uso.

| Arquivo | Testes | O que verifica |
|---|---|---|
| `upload.cy.ts` | 4 | Carregamento, área de upload, envio com redirecionamento, arquivo inválido |
| `dashboard.cy.ts` | 8 | Carregamento, score, risco, sensores, tabela, detalhes de um lote, menu, volta ao upload |
| `filters-pagination.cy.ts` | 5 | Filtros por score e período, limpeza do filtro, paginação |

```bash
npm run test:e2e                                          # todos
npm run test:e2e -- --spec "cypress/e2e/upload.cy.ts"     # um arquivo
npm run test:e2e:open                                     # interface gráfica
```

No GitHub Actions, o E2E tem disparo manual (`e2e-tests.yml`).
