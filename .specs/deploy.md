# Deploy - BiotecPredict

**Versão**: 0.2.0  
**Data**: Dezembro de 2026  
**Status**: Deploy local com Docker Compose

---

## 🎯 Objetivo

Guia completo para deploy do BiotecPredict em ambiente local com Docker Compose, contendo backend FastAPI e frontend React. O banco de dados é SQLite (arquivo local, sem container necessário).

---

## 📋 Pré-requisitos ✅

### Windows ✅
- ✅ Docker Desktop instalado (https://www.docker.com/products/docker-desktop)
- ✅ Docker Compose (incluído no Docker Desktop)
- ✅ Mínimo 4GB RAM disponível
- ✅ Portas 80, 8000 disponíveis

### Mac/Linux ✅
- ✅ Docker instalado
- ✅ Docker Compose instalado
- ✅ Mínimo 4GB RAM disponível

---

## 🚀 Início Rápido (3 passos) ✅

### 1. Abra Terminal/CMD

**Windows**: Pressione `Win + R`, digite `cmd`, Enter  
**Mac/Linux**: Abra Terminal

### 2. Navegue até deploy

```bash
cd Projeto-avaliativo-M1-2-BiotecPredict/deploy
```

### 3. Execute o script

**Windows**:
```cmd
start.bat
```

**Mac/Linux**:
```bash
chmod +x start.sh
./start.sh
```

**Pronto!** Sistema rodando em http://localhost

---

## 📁 Arquivos de Deploy

| Arquivo | Descrição |
|---------|-----------|
| `docker-compose.yml` | Orquestração: backend + frontend + bind mount do banco SQLite |
| `Dockerfile.backend` | Python 3.11-slim + uvicorn; health check em /health |
| `Dockerfile.frontend` | Build Node 20 → servido por nginx Alpine |
| `nginx.conf` | Proxy /api, /health, /docs e /openapi.json para backend:8000; fallback SPA para React Router |
| `start.bat` | start / stop / restart / logs / status / clean (Windows) |
| `start.sh` | Mesmo para Mac/Linux |
| `../.env.example` | Única variável, opcional e só para uso sem Docker: `DATABASE_URL` |

---

## 🐳 Containers Inclusos (2 Total)

```
┌─────────────────────────────────────────────────────┐
│  1. FastAPI Backend    2. React Frontend (nginx)    │
│  SQLite em backend/data/ (bind mount)               │
└─────────────────────────────────────────────────────┘
```

### 1. FastAPI Backend
- **Porta**: 8000 (apenas localhost)
- **Função**: API REST
- **Endpoints**: /api/v1/*

### 2. React Frontend
- **Porta**: 80 (apenas localhost)
- **Função**: Interface web
- **Build**: Vite otimizado

---

## 🌐 Acessar o Sistema

| Serviço | URL | Acesso |
|---------|-----|--------|
| **Frontend** | http://localhost | Local |
| **API** | http://localhost:8000/api | Local |
| **Swagger** | http://localhost:8000/docs | Local |
| **ReDoc** | http://localhost:8000/redoc | Local |

---

## 🎮 Comandos Disponíveis

### Windows
```cmd
start.bat start    # Iniciar sistema
start.bat stop     # Parar sistema
start.bat restart  # Reiniciar sistema
start.bat logs     # Ver logs
start.bat status   # Ver status
start.bat clean    # Remover os containers (preserva o banco)
```

### Mac/Linux
```bash
./start.sh start    # Iniciar sistema
./start.sh stop     # Parar sistema
./start.sh restart  # Reiniciar sistema
./start.sh logs     # Ver logs
./start.sh status   # Ver status
./start.sh clean    # Remover os containers (preserva o banco)
```

### Ver Logs de um Serviço Específico

```bash
# Windows
start.bat logs backend
start.bat logs frontend
# Mac/Linux
./start.sh logs backend
./start.sh logs frontend
```

---

## 🔧 Configuração

O Docker Compose não usa arquivo `.env`: o caminho do banco já está em `docker-compose.yml`. Fora do Docker, `DATABASE_URL` sobrepõe o padrão `backend/data/Biotecpredict.db`; defina-a no terminal, pois o backend não carrega `.env` sozinho.

---

## 💾 Backup

Não há backup automático. O banco é um único arquivo, o mesmo dentro e fora do Docker: `backend/data/Biotecpredict.db` (ver `.specs/structure.md`). Pare o sistema antes de copiar ou restaurar:

```bash
./start.sh stop
cp ../backend/data/Biotecpredict.db ../backend/data/Biotecpredict-backup-$(date +%Y%m%d).db
./start.sh start
```

Para restaurar, faça a cópia no sentido inverso. Arquivos `*.db` são ignorados pelo git.

---

## 🛑 Parar o Sistema

### Parar temporariamente (dados preservados)

```bash
start.bat stop     # Windows
./start.sh stop    # Mac/Linux
```

Para reiniciar:

```bash
start.bat start    # Windows
./start.sh start   # Mac/Linux
```

### Remover os containers

```bash
start.bat clean    # Windows
./start.sh clean   # Mac/Linux
```

O banco em `backend/data/` é preservado.

---

## 📋 Checklist de Deploy

- [ ] Docker Desktop instalado
- [ ] Executado `start.bat` (ou `start.sh`)
- [ ] Acessado http://localhost
- [ ] Verificado status em http://localhost:8000/health
- [ ] Logs verificados (sem erros)

---

## 🔐 Segurança

### Portas Expostas
- 80 (Frontend, que repassa `/api/`): apenas localhost
- 8000 (Backend): apenas localhost
- ✅ SQLite - arquivo local (sem porta de rede exposta)

### Security Headers
- ✅ Sem CORS: frontend e API usam a mesma origem
- ❌ Autenticação, HTTPS e rate limiting: não implementados. Não exponha a aplicação à internet sem eles

---

## 🚀 Próximos Passos

1. ✅ Clonar repositório
2. ✅ Executar `start.bat` (ou `start.sh`)
3. ✅ Acessar http://localhost
4. ✅ Fazer upload de CSV
5. ✅ Visualizar resultados

---

**Versão**: 0.2.0  
**Data**: Dezembro de 2026  
**Status**: ✅ Deploy local funcional
