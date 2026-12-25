# Changelog

Alterações de cada versão, agrupadas por tipo.

## v1.1.0

### feat
- Dashboard mostra os detalhes de qualquer lote do histórico
- Dashboard mostra quantas leituras de cada sensor saíram da faixa aceitável
- Upload informa leituras lidas, descartadas e avisos
- Upload aceita o CSV do Excel em português (`;`, vírgula decimal e cp1252), até 10 MB
- API devolve o disclaimer nas respostas de análise

### fix
- Um sensor conta no risco quando mais de 10% das suas leituras saem da faixa aceitável, em vez de usar a média do lote
- Lote e leituras são gravados em uma única transação
- Portas do Docker e servidor de desenvolvimento restritos a localhost
- Filtro por status removido do dashboard: todo lote gravado é `COMPLETED`

### chore
- Vite 6.4 e Vitest 4.1, sem as vulnerabilidades críticas das versões anteriores
- ESLint e testes de API bloqueiam o CI
- Faixas dos sensores em fonte única; código e dependências sem uso removidos

### docs
- Documentação alinhada ao que está implementado; o restante fica no roadmap do README

## v1.0.0

Primeira versão completa: upload de CSV, score de compliance, predição de risco, dashboard, testes, CI/CD e Docker.
