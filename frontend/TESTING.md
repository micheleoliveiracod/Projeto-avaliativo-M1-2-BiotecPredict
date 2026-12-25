# Testes do Frontend

## Testes unitários (Vitest)

20 testes, em `Dashboard.test.tsx` e `UploadCard.test.tsx`, com a API simulada.

```bash
npx vitest run                               # suíte completa
npx vitest run src/components/UploadCard     # um componente
npm run test:coverage -- --run               # com cobertura
```

Cobertura de linhas: 78,5% no total; `Dashboard.tsx` 99,3% e `UploadCard.tsx` 96,5% (dezembro de 2026).

## Testes E2E (Cypress)

17 testes, em `cypress/e2e/`. Exigem o frontend em `http://localhost:3000` e o backend na porta 8001. O teste de upload grava um lote real no banco em uso.

| Arquivo | Testes | O que verifica |
|---|---|---|
| `upload.cy.ts` | 4 | Carregamento, área de upload, envio com redirecionamento, arquivo inválido |
| `dashboard.cy.ts` | 7 | Carregamento, score, risco, sensores, tabela, menu, volta ao upload |
| `filters-pagination.cy.ts` | 6 | Filtros por status, score e período, limpeza do filtro, paginação |

```bash
npm run test:e2e                                          # todos
npm run test:e2e -- --spec "cypress/e2e/upload.cy.ts"     # um arquivo
npm run test:e2e:open                                     # interface gráfica
```

No GitHub Actions, o E2E tem disparo manual (`e2e-tests.yml`).
