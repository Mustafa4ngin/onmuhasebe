@echo off
REM Windows'ta tek tıkla çalıştırma script'i
REM Otomatik olarak Docker ve WSL2'yi kurar

echo ========================================
echo On Muhasebe Programi Baslatiliyor...
echo ========================================
echo.

REM Admin yetkisi kontrolü
net session >nul 2>&1
if errorlevel 1 (
    echo Admin yetkisi gerekli. Script yeniden baslatiliyor...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

REM Docker kontrolü ve kurulumu
docker info >nul 2>&1
if errorlevel 1 (
    echo Docker bulunamadi. Kurulum yapiliyor...
    echo.
    
    REM winget ile Docker Desktop kurulumu
    where winget >nul 2>&1
    if not errorlevel 1 (
        echo Docker Desktop kuruluyor (winget ile)...
        winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
        echo.
        echo Docker Desktop kuruldu. Lutfen Docker Desktop'i baslatin ve bu script'i tekrar calistirin.
        echo Bilgisayari yeniden baslatmaniz gerekebilir.
        pause
        exit /b 0
    ) else (
        echo winget bulunamadi. Lutfen Docker Desktop'i manuel olarak kurun:
        echo https://www.docker.com/products/docker-desktop
        pause
        exit /b 1
    )
)

REM Docker Desktop'ın çalıştığını kontrol et (birkaç kez dene)
echo Docker Desktop'in baslatilmasini bekliyorum...
set DOCKER_READY=0
for /L %%i in (1,1,30) do (
    docker info >nul 2>&1
    if not errorlevel 1 (
        set DOCKER_READY=1
        goto docker_ready
    )
    timeout /t 2 /nobreak >nul
    echo Deneme %%i/30...
)

:docker_ready
if %DOCKER_READY%==0 (
    echo.
    echo Docker Desktop calismiyor veya baslatilamadi!
    echo Docker Desktop'i manuel olarak baslatin ve tekrar deneyin.
    pause
    exit /b 1
)

echo Docker Desktop hazir!
echo.

REM WSL2 kontrolü ve kurulumu
where wsl >nul 2>&1
if errorlevel 1 (
    echo WSL2 bulunamadi. Kurulum yapiliyor...
    echo.
    echo WSL2 kuruluyor (bu biraz surebilir)...
    wsl --install --quiet --no-distribution
    echo.
    echo WSL2 kuruldu. Bilgisayari yeniden baslatmaniz gerekiyor.
    echo Yeniden baslattiktan sonra bu script'i tekrar calistirin.
    pause
    exit /b 0
)

REM WSL2'nin aktif olduğunu kontrol et
wsl --status >nul 2>&1
if errorlevel 1 (
    echo WSL2 kurulu ama aktif degil. Etkinlestiriliyor...
    dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
    dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
    echo.
    echo WSL2 etkinlestirildi. Bilgisayari yeniden baslatmaniz gerekiyor.
    pause
    exit /b 0
)

echo WSL2 hazir!
echo.

REM Eski container'ları temizle
echo Eski container'lar temizleniyor...
docker-compose down >nul 2>&1

REM Container'ları başlat
echo Container'lar baslatiliyor...
docker-compose up --build -d

REM Container'ların başlamasını bekle
echo Container'larin baslamasini bekliyorum...
timeout /t 10 /nobreak >nul

REM GUI açma (WSL2 varsa direkt, yoksa browser)
echo.
echo ========================================
echo Program hazir!
echo ========================================
echo.
where wsl >nul 2>&1
if not errorlevel 1 (
    echo WSL2 bulundu - direkt GUI acilacak (X11 ile).
) else (
    echo WSL2 yok - browser'da acilacak.
    echo Browser otomatik aciliyor...
    echo Eger acilmazsa manuel olarak su adresi acin:
    echo   http://localhost:6080
)
echo.
timeout /t 2 /nobreak >nul
start http://localhost:6080
echo.
echo Program kapandiginda container'lar otomatik durdurulacak.
echo.

REM App container'ını izle, durduğunda tüm compose'u durdur
:loop
docker inspect -f "{{.State.Status}}" onmuhasebe_app >nul 2>&1
if errorlevel 1 (
    echo.
    echo Program kapandi. Container'lar durduruluyor...
    docker-compose down
    pause
    exit /b 0
)

for /f "tokens=*" %%i in ('docker inspect -f "{{.State.Status}}" onmuhasebe_app 2^>nul') do set CONTAINER_STATUS=%%i

if "%CONTAINER_STATUS%"=="exited" (
    echo.
    echo Program kapandi. Container'lar durduruluyor...
    docker-compose down
    pause
    exit /b 0
)

timeout /t 2 /nobreak >nul
goto loop

