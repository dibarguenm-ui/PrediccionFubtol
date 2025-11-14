@echo off
echo.
echo ================================================
echo INICIANDO SERVIDOR DJANGO
echo ================================================
echo.

REM Limpiar variables de entorno de email previas
set EMAIL_BACKEND=
set EMAIL_HOST=
set EMAIL_PORT=
set EMAIL_USE_TLS=
set EMAIL_USE_SSL=
set EMAIL_HOST_USER=
set EMAIL_HOST_PASSWORD=
set DEFAULT_FROM_EMAIL=
set EMAIL_FILE_PATH=

REM Establecer variables de entorno desde .env
for /f "tokens=1,2 delims==" %%a in (.env) do (
    if not "%%a"=="" if not "%%b"=="" (
        set "%%a=%%b"
    )
)

echo Configuracion cargada:
echo - Base de datos: %DB_NAME%
echo - Usuario: %DB_USER%
echo - Host: %DB_HOST%:%DB_PORT%
echo - Email Host: %EMAIL_HOST%
echo - Email User: %EMAIL_HOST_USER%
echo.

echo Iniciando servidor...
python manage.py runserver

pause
