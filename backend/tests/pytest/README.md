# Testes do backend

```bash
cd backend
pytest tests/pytest/                                   # suíte completa
pytest tests/pytest/ --cov=. --cov-report=term         # com cobertura
```

| Pasta | O que cobre |
|---|---|
| `unit/` | Leitura do CSV, validação e outliers |
| `test_services/` | Score e risco; o risco é conferido nas 32 combinações de sensores |
| `repositories/` | Gravação em transação única e ordenação |
| `integration/` | Rotas da API e resultados tabelados dos fixtures CSV |
| `database/` | Configuração e criação das tabelas |

`conftest.py` força um SQLite em memória: os testes não tocam o banco local.
