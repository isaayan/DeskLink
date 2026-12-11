@echo off
title DeskLink Bilgisayar Sunucusu
cd /d "%~dp0pc-server"

set "DESKLINK_EXE=%~dp0pc-server\dist\DeskLink\DeskLink.exe"
set "DESKLINK_SOURCE_DIR=%~dp0pc-server"
set "DESKLINK_WEB_DIR=%~dp0mobile-web"

if exist "%DESKLINK_EXE%" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%DESKLINK_SOURCE_DIR%\Check-DeskLinkBuild.ps1" -ExecutablePath "%DESKLINK_EXE%" -SourceRoot "%DESKLINK_SOURCE_DIR%" -WebRoot "%DESKLINK_WEB_DIR%"
    if not errorlevel 1 goto run_desklink
    echo [DeskLink] Kaynak dosyalar uygulamadan yeni. Guncel uygulama yeniden olusturuluyor...
)

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import fastapi,uvicorn,websockets,mss,PIL,qrcode" >nul 2>&1
    if errorlevel 1 (
        echo [DeskLink] Python kutuphaneleri eksik. Kurulum baslatiliyor...
        call "%~dp0scripts\windows\Kurulum.bat"
        if errorlevel 1 exit /b 1
    )
) else (
    echo [DeskLink] Sanal ortam bulunamadi. Kurulum baslatiliyor...
    call "%~dp0scripts\windows\Kurulum.bat"
    if errorlevel 1 exit /b 1
)

call "%~dp0scripts\windows\Build-DeskLink.bat"
if errorlevel 1 (
    echo.
    echo [DeskLink] Simge gomulu Windows uygulamasi olusturulamadi.
    echo Kaynaktan calistirmak icin .venv\Scripts\python.exe desktop_app.py komutunu kullanabilirsiniz.
    pause
    exit /b 1
)

:run_desklink
"%DESKLINK_EXE%"
if errorlevel 1 (
    echo.
    echo [DeskLink] Masaustu uygulamasi baslatilamadi. Hata ayrintisi:
    pause
    exit /b 1
)
