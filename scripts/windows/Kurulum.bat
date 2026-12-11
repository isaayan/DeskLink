@echo off
title DeskLink Kurulum
echo ==========================================
echo   DeskLink Ilk Kurulum Baslatiliyor...
echo ==========================================
cd /d "%~dp0..\..\pc-server"

python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo HATA: Python komutu bulunamadi.
    echo Python 3.10 veya daha yeni surumu kurup PATH'e ekleyin.
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo.
    echo HATA: Python 3.10 veya daha yeni bir surum gereklidir.
    python --version
    pause
    exit /b 1
)

set "VENV_BROKEN=0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
    if errorlevel 1 set "VENV_BROKEN=1"
) else (
    set "VENV_BROKEN=1"
)

if "%VENV_BROKEN%"=="1" (
    echo [1/2] Eski veya bozuk Python sanal ortami yeniden olusturuluyor...
    if exist ".venv" rmdir /s /q ".venv"
    python -m venv .venv
    if errorlevel 1 (
        echo HATA: Sanal ortam olusturulamadi.
        pause
        exit /b 1
    )
) else (
    echo [1/2] Python sanal ortami zaten kullanilabilir.
)

echo [2/2] Gerekli kutuphaneler yukleniyor...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo HATA: Kutuphaneler yuklenemedi. Internet baglantisini ve hata mesajlarini kontrol edin.
    pause
    exit /b 1
)

echo.
echo Kurulum tamamlandi! Artik Baslat.bat dosyasina cift tiklayabilirsiniz.
pause
