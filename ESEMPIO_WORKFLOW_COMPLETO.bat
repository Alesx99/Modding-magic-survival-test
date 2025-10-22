@echo off
REM Magic Survival - Esempio Workflow Completo
REM Questo script mostra tutti i comandi necessari (NON eseguirlo direttamente)
REM Alesx

echo ================================================================================
echo MAGIC SURVIVAL - WORKFLOW COMPLETO ESEMPIO
echo Alesx
echo ================================================================================
echo.
echo ATTENZIONE: Questo e' un file di esempio che mostra i comandi.
echo            NON eseguire direttamente - copia e incolla i comandi uno alla volta!
echo.
pause
cls

echo ================================================================================
echo FASE 1: SETUP INIZIALE (una volta sola)
echo ================================================================================
echo.

echo [1.1] Installa Frida su PC
pip install frida-tools
echo.

echo [1.2] Scarica Frida Server per Android
echo      Vai su: https://github.com/frida/frida/releases
echo      Scarica: frida-server-XX.X.X-android-arm64.xz
echo      Estrai il file e rinominalo in "frida-server"
echo.
pause

echo [1.3] Verifica dispositivo Android
adb devices
echo      Dovresti vedere il tuo dispositivo nella lista
echo.
pause

echo [1.4] Trasferisci Frida Server su Android
adb push frida-server /data/local/tmp/
adb shell "chmod 755 /data/local/tmp/frida-server"
echo.
pause

echo ================================================================================
echo FASE 2: BACKUP DEI SALVATAGGI ORIGINALI (CRITICO!)
echo ================================================================================
echo.

echo [2.1] Backup tramite ADB
adb pull /data/data/com.vkslrzm.Zombie/files/ backup_originale/
echo.

echo [2.2] OPPURE usa Save Manager
python save_manager.py
echo      Scegli opzione 2: Backup di tutti i salvataggi
echo.
pause

echo ================================================================================
echo FASE 3: CATTURA CHIAVE AES CON FRIDA
echo ================================================================================
echo.

echo [3.1] Avvia Frida Server su Android (in una finestra separata)
echo      Su Android (da terminale ADB):
adb shell
su
/data/local/tmp/frida-server
echo.

echo [3.2] In un'altra finestra, verifica che Frida Server sia in esecuzione
adb shell "ps | grep frida"
echo.
pause

echo [3.3] Hook Magic Survival con Frida
echo      METODO A - Se il gioco NON e' ancora aperto:
frida -U -f com.vkslrzm.Zombie -l frida_magic_survival.js

echo      METODO B - Se il gioco e' gia' aperto:
frida -U com.vkslrzm.Zombie -l frida_magic_survival.js
echo.
pause

echo [3.4] Nel gioco:
echo      - Gioca normalmente
echo      - Vai nel menu e fai un SALVATAGGIO MANUALE
echo      - Frida loggera' tutte le operazioni
echo      - La chiave AES verra' salvata in /sdcard/magic_survival_key.txt
echo.
pause

echo [3.5] Recupera la chiave dal dispositivo
adb pull /sdcard/magic_survival_key.txt
echo      Apri il file e copia la chiave (stringa esadecimale)
echo.
pause

echo ================================================================================
echo FASE 4: SCARICA SALVATAGGI DAL DISPOSITIVO
echo ================================================================================
echo.

echo [4.1] Scarica tutti i file
adb pull /data/data/com.vkslrzm.Zombie/files/ current_saves/
echo.
pause

echo ================================================================================
echo FASE 5: DECRITTOGRAFA E MODIFICA
echo ================================================================================
echo.

echo [5.1] Usa lo script di decrittazione
python decrypt_with_key.py
echo.
echo      Inserisci la chiave estratta con Frida
echo      Scegli opzione 2: Decrittografa tutti i file
echo      I file decrittati saranno in: decrypted/
echo.
pause

echo [5.2] Modifica i file JSON decrittati
echo      Usa un editor di testo (Notepad++, VS Code, etc.)
echo      Esempi di modifiche:
echo        - Aumenta oro/risorse
echo        - Sblocca artefatti
echo        - Modifica livelli abilita'
echo        - etc.
echo.
echo      IMPORTANTE: Mantieni la struttura JSON valida!
echo                  Usa https://jsonlint.com/ per verificare
echo.
pause

echo [5.3] Ricrittografa i file modificati
python decrypt_with_key.py
echo      Scegli opzione 3: Modifica e ricrittografa file
echo      I file criptati saranno in: encrypted/
echo.
pause

echo ================================================================================
echo FASE 6: TRASFERISCI SUL DISPOSITIVO
echo ================================================================================
echo.

echo [6.1] BACKUP DI SICUREZZA (di nuovo, per sicurezza!)
adb pull /data/data/com.vkslrzm.Zombie/files/ backup_prima_modifica/
echo.

echo [6.2] Chiudi completamente Magic Survival
adb shell am force-stop com.vkslrzm.Zombie
echo.
pause

echo [6.3] Trasferisci file modificati
adb push encrypted/*.json /data/data/com.vkslrzm.Zombie/files/
echo.
pause

echo [6.4] Correggi permessi (IMPORTANTE!)
adb shell
su
cd /data/data/com.vkslrzm.Zombie/files/
chmod 660 *.json
ls -la
echo      Controlla che owner e permessi siano corretti
echo      (dovrebbero essere simili ai file originali)
exit
exit
echo.
pause

echo ================================================================================
echo FASE 7: TEST E SINCRONIZZAZIONE CLOUD
echo ================================================================================
echo.

echo [7.1] Avvia Magic Survival
echo      Controlla che:
echo        - Il gioco si avvia correttamente
echo        - Le modifiche sono presenti
echo        - Non ci sono errori
echo.
pause

echo [7.2] Se tutto funziona, sincronizza con il cloud
echo      Nel gioco:
echo        - Vai in Impostazioni
echo        - Trova opzione "Cloud Save" o "Backup"
echo        - Forza un upload/sincronizzazione
echo        - Il gioco carichera' i salvataggi modificati sul cloud
echo.
pause

echo ================================================================================
echo FASE 8: RIPRISTINO (se qualcosa va storto)
echo ================================================================================
echo.

echo [8.1] Se il gioco non funziona o i dati sono corrotti:
echo.

echo      Metodo A - Ripristina da backup locale:
python save_manager.py
echo      Scegli opzione 3: Ripristina da backup
echo.

echo      Metodo B - Ripristina manualmente:
adb push backup_originale/*.json /data/data/com.vkslrzm.Zombie/files/
adb shell
su
cd /data/data/com.vkslrzm.Zombie/files/
chmod 660 *.json
exit
exit
echo.

echo      Metodo C - Reinstalla il gioco
echo      (perderai i progressi non salvati sul cloud)
echo.

echo ================================================================================
echo FINE WORKFLOW
echo ================================================================================
echo.
echo Congratulazioni! Se hai seguito tutti i passaggi dovresti avere:
echo   [OK] Chiave AES estratta
echo   [OK] Salvataggi modificati
echo   [OK] Modifiche caricate sul dispositivo
echo   [OK] Sincronizzazione cloud completata
echo.
echo Per ulteriori informazioni:
echo   - README.md
echo   - GUIDA_MODDING_MAGIC_SURVIVAL.md
echo   - RIEPILOGO_FINALE.txt
echo.
echo Buon gaming!
echo.
echo Alesx
echo ================================================================================

pause


