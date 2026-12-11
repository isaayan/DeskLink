@echo off
setlocal
title DeskLink Windows Uygulamasi Olustur
cd /d "%~dp0..\..\pc-server"

if not exist ".venv\Scripts\python.exe" (
    echo [DeskLink] Python ortami bulunamadi. Once Kurulum.bat calistiriliyor...
    call "%~dp0Kurulum.bat"
    if errorlevel 1 exit /b 1
)

echo [DeskLink] Windows uygulama simgesi icin paketleme araclari kontrol ediliyor...
".venv\Scripts\python.exe" -m pip install -r build-requirements.txt
if errorlevel 1 (
    echo.
    echo HATA: PyInstaller yuklenemedi. Internet baglantisini ve hata mesajlarini kontrol edin.
    pause
    exit /b 1
)

set "DESKLINK_CONFIG_BACKUP="
set "DESKLINK_CONFIG_BACKUP_CREATED="
if not exist "dist\DeskLink\config.json" goto build_executable
set "DESKLINK_CONFIG_BACKUP=%TEMP%\DeskLink-config-%RANDOM%-%RANDOM%.json"
call :backup_config
if errorlevel 1 (
    echo.
    echo HATA: Mevcut PIN yapilandirmasi yedeklenemedi.
    exit /b 1
)

:build_executable
echo [DeskLink] DeskLink.exe olusturuluyor...
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --distpath dist --workpath build DeskLink.spec
if errorlevel 1 (
    call :restore_config
    if errorlevel 1 echo HATA: PIN yedegi geri yuklenemedi: "%DESKLINK_CONFIG_BACKUP%"
    echo.
    echo HATA: Windows uygulamasi olusturulamadi.
    pause
    exit /b 1
)

call :restore_config
if errorlevel 1 (
    echo.
    echo HATA: PIN yapilandirmasi geri yuklenemedi: "%DESKLINK_CONFIG_BACKUP%"
    exit /b 1
)

echo.
echo Uygulama hazir: pc-server\dist\DeskLink\DeskLink.exe
endlocal
exit /b 0

:backup_config
if exist "%DESKLINK_CONFIG_BACKUP%" exit /b 1
copy /y "dist\DeskLink\config.json" "%DESKLINK_CONFIG_BACKUP%" >nul
if errorlevel 1 exit /b 1
set "DESKLINK_CONFIG_BACKUP_CREATED=1"
exit /b 0

:restore_config
if not defined DESKLINK_CONFIG_BACKUP_CREATED exit /b 0
if not exist "%DESKLINK_CONFIG_BACKUP%" exit /b 1
if not exist "dist\DeskLink" mkdir "dist\DeskLink"
copy /y "%DESKLINK_CONFIG_BACKUP%" "dist\DeskLink\config.json" >nul
if errorlevel 1 exit /b 1
del "%DESKLINK_CONFIG_BACKUP%"
set "DESKLINK_CONFIG_BACKUP_CREATED="
exit /b 0
