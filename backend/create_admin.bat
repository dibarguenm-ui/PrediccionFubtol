@echo off
setlocal EnableDelayedExpansion

echo.
echo ================================================
echo CREANDO USUARIO ADMINISTRADOR
echo ================================================
echo.

REM Cargar variables desde .env
for /f "usebackq tokens=1,* delims==" %%a in (".env") do (
    if not "%%a"=="" if not "%%b"=="" (
        set "%%a=%%b"
    )
)

echo Configuracion cargada
echo - Base de datos: %DB_NAME%
echo - Usuario DB: %DB_USER%
echo.

python create_admin.py

echo.
pause
