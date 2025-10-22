@echo off
REM Magic Survival - Setup Frida per Modding
REM Alesx

echo ============================================================
echo Magic Survival - Setup Frida
echo Alesx
echo ============================================================
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato. Installalo da python.org
    pause
    exit /b 1
)

echo [OK] Python trovato
echo.

REM Installa Frida
echo [1] Installazione Frida-tools...
pip install frida-tools
if errorlevel 1 (
    echo [ERRORE] Installazione Frida fallita
    pause
    exit /b 1
)

echo [OK] Frida-tools installato
echo.

REM Controlla ADB
echo [2] Verifica ADB...
adb version >nul 2>&1
if errorlevel 1 (
    echo [ATTENZIONE] ADB non trovato nel PATH
    echo Scaricalo da: https://developer.android.com/studio/releases/platform-tools
    echo Oppure installa Android Studio
    pause
) else (
    echo [OK] ADB trovato
)
echo.

REM Informazioni Frida Server
echo [3] Frida Server per Android
echo.
echo Per usare Frida devi scaricare Frida Server per Android:
echo.
echo 1. Vai su: https://github.com/frida/frida/releases
echo 2. Scarica la versione corrispondente alla tua architettura:
echo    - frida-server-*-android-arm64.xz (dispositivi moderni 64-bit)
echo    - frida-server-*-android-arm.xz (dispositivi 32-bit)
echo 3. Estrai il file .xz
echo 4. Rinominalo in "frida-server"
echo 5. Esegui: adb push frida-server /data/local/tmp/
echo 6. Esegui: adb shell "chmod 755 /data/local/tmp/frida-server"
echo 7. Esegui: adb shell "/data/local/tmp/frida-server &"
echo.

pause
echo.

REM Controlla dispositivo
echo [4] Verifica dispositivo Android...
adb devices
echo.
echo Se vedi il tuo dispositivo nella lista, sei pronto!
echo.

echo ============================================================
echo Setup completato!
echo ============================================================
echo.
echo PROSSIMI PASSI:
echo.
echo 1. Assicurati che Frida Server sia in esecuzione su Android
echo 2. Apri Magic Survival sul dispositivo
echo 3. Esegui: frida -U -f com.vkslrzm.Zombie -l frida_magic_survival.js
echo    OPPURE se il gioco è già aperto:
echo    frida -U com.vkslrzm.Zombie -l frida_magic_survival.js
echo 4. Gioca e salva il gioco
echo 5. Frida loggera' tutte le operazioni crypto e salvataggi
echo 6. La chiave AES sara' salvata in /sdcard/magic_survival_key.txt
echo.
echo Per maggiori informazioni, leggi: GUIDA_MODDING_MAGIC_SURVIVAL.md
echo.

pause


