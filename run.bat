@echo off
cd /d "%~dp0"

echo ============================================
echo   Facturador SAT - CFDI 4.0
echo ============================================
echo.

if not exist "venv" (
    echo [!] Creando entorno virtual...
    python -m venv venv
    echo [+] Entorno virtual creado.
    call venv\Scripts\activate.bat
    echo [!] Instalando dependencias...
    pip install -r backend\requirements.txt --quiet
    echo [+] Dependencias instaladas.
) else (
    call venv\Scripts\activate.bat
)

REM Ensure data directories exist
if not exist "data\csd" mkdir data\csd
if not exist "data\generated" mkdir data\generated

echo.
echo [+] Iniciando servidor en http://127.0.0.1:8000
echo [+] Presiona Ctrl+C para detener
echo.

start http://127.0.0.1:8000
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

pause
