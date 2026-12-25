@echo off
setlocal enabledelayedexpansion

set ACTION=%1
if "%ACTION%"=="" set ACTION=start

cd /d "%~dp0"

if "%ACTION%"=="start" (
    echo [BiotecPredict] Iniciando sistema...
    docker compose up -d --build --wait || goto fail
    echo.
    echo [OK] Sistema iniciado!
    echo.
    echo   Frontend:  http://localhost
    echo   API:       http://localhost:8000/api
    echo   Swagger:   http://localhost:8000/docs
    echo.
    goto end
)

if "%ACTION%"=="stop" (
    echo [BiotecPredict] Parando sistema...
    docker compose stop || goto fail
    echo [OK] Sistema parado.
    goto end
)

if "%ACTION%"=="restart" (
    echo [BiotecPredict] Reiniciando sistema...
    docker compose restart || goto fail
    echo [OK] Sistema reiniciado.
    goto end
)

if "%ACTION%"=="logs" (
    if "%2"=="" (
        docker compose logs -f
    ) else (
        docker compose logs -f %2
    )
    goto end
)

if "%ACTION%"=="status" (
    docker compose ps
    goto end
)

if "%ACTION%"=="clean" (
    echo [AVISO] Isso vai remover os containers!
    echo O banco de dados NAO e apagado - fica em backend\data\Biotecpredict.db.
    set /p CONFIRM="Tem certeza? (s/N): "
    if /i "!CONFIRM!"=="s" (
        docker compose down -v || goto fail
        echo [OK] Containers removidos. Banco de dados preservado.
    ) else (
        echo Operacao cancelada.
    )
    goto end
)

echo Uso: start.bat [start^|stop^|restart^|logs^|status^|clean]
echo.
echo   start    - Iniciar o sistema (default)
echo   stop     - Parar o sistema
echo   restart  - Reiniciar o sistema
echo   logs     - Ver logs (logs backend / logs frontend)
echo   status   - Ver status dos containers
echo   clean    - Remover os containers (preserva o banco)

:end
endlocal
exit /b 0

:fail
echo [ERRO] O comando do Docker falhou. Verifique se o Docker esta em execucao.
endlocal
exit /b 1
