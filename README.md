# Magic Survival - Save Modding Tools

**Autore:** Alesx  
**Versione:** 1.0  
**Gioco:** Magic Survival (com.vkslrzm.Zombie)

---

## 📋 Panoramica

Questo progetto contiene strumenti e guide per analizzare e modificare i salvataggi di Magic Survival. Il gioco utilizza crittografia AES device-bound, quindi la modifica diretta dei file non è possibile offline.

## 🚀 Quick Start

### Metodo 1: Frida (Consigliato)

1. **Setup Frida**:
   ```batch
   setup_frida.bat
   ```

2. **Avvia Frida Server su Android** (root richiesto):
   ```bash
   adb push frida-server /data/local/tmp/
   adb shell "chmod 755 /data/local/tmp/frida-server"
   adb shell "/data/local/tmp/frida-server &"
   ```

3. **Hook il gioco**:
   ```bash
   frida -U -f com.vkslrzm.Zombie -l frida_magic_survival.js
   ```

4. **Gioca e salva** - Frida intercetterà e loggherà tutto, inclusa la chiave AES!

### Metodo 2: Save Manager

Per gestire backup e restore dei salvataggi:

```bash
python save_manager.py
```

## 📂 Contenuto del Repository

```
.
├── README.md                           # Questo file
├── GUIDA_MODDING_MAGIC_SURVIVAL.md    # Guida completa in italiano
├── setup_frida.bat                     # Setup automatico Frida (Windows)
│
├── frida_magic_survival.js             # Script Frida per hooking
├── save_manager.py                     # Gestore salvataggi con backup
│
├── decoder_analyzer.py                 # Analizzatore formato file
├── advanced_decoder.py                 # Decoder con supporto AES
├── il2cpp_analyzer.py                  # Estrattore stringhe da metadata
├── pattern_analyzer.py                 # Analizzatore pattern binari
│
├── files/                              # File di salvataggio (criptati)
│   ├── Array_Int_AutoSaveGame.json
│   ├── Array_Float_AutoSaveGame.json
│   ├── List_GlobalValue.json
│   └── ... (altri file)
│
├── backups/                            # Backup automatici (creati da save_manager)
└── il2cpp_analysis.txt                 # Report analisi metadata
```

## 🔧 Strumenti Inclusi

### 1. **frida_magic_survival.js**
Script Frida che:
- Intercetta operazioni File I/O
- Logga encode/decode Base64
- **Cattura la chiave AES** durante encryption/decryption
- Salva la chiave in `/sdcard/magic_survival_key.txt`

### 2. **save_manager.py**
Gestore interattivo per:
- Creare backup automatici con timestamp
- Ripristinare da backup
- Esportare salvataggi per dispositivo
- Visualizzare informazioni sui file

### 3. **Script Analisi**
- `decoder_analyzer.py` - Analizza formato encoding
- `advanced_decoder.py` - Prova decrittazione AES con chiavi comuni
- `il2cpp_analyzer.py` - Estrae stringhe e chiavi da metadata Unity
- `pattern_analyzer.py` - Analizza pattern binari

## 📖 Documentazione

### Guida Completa

Leggi **[GUIDA_MODDING_MAGIC_SURVIVAL.md](GUIDA_MODDING_MAGIC_SURVIVAL.md)** per:
- Spiegazione dettagliata del sistema di crittografia
- 4 metodi diversi di modding (Frida, Lucky Patcher, APK Modding, GameGuardian)
- Istruzioni passo-passo per ogni metodo
- Risoluzione problemi comuni
- FAQ

### Analisi Tecnica

#### Sistema di Salvataggio

- **Formato**: Base64(AES(JSON))
- **Algoritmo**: AES-128/256 CBC
- **Chiave**: Generata da `SystemInfo` del dispositivo Android
- **IV**: Embedded nei dati
- **Posizione**: `/data/data/com.vkslrzm.Zombie/files/`

#### File Principali

| File | Descrizione | Dimensione |
|------|-------------|------------|
| `Array_Int_AutoSaveGame.json` | Salvataggio automatico (int) | ~608 bytes |
| `Array_Float_AutoSaveGame.json` | Salvataggio automatico (float) | ~1216 bytes |
| `List_GlobalValue.json` | Valori globali | ~96 bytes |
| `List_ArtifactObtain_AutoSave.json` | Artefatti ottenuti | ~16 bytes |
| `Array_ResearchCore_Level.json` | Livelli ricerca | ~112 bytes |

## 🎯 Workflow Consigliato

### Per Estrarre la Chiave AES

1. Setup Frida (una volta sola):
   ```batch
   setup_frida.bat
   ```

2. Avvia Frida Server su Android

3. Hook Magic Survival:
   ```bash
   frida -U com.vkslrzm.Zombie -l frida_magic_survival.js
   ```

4. Nel gioco, fai un salvataggio manuale

5. Recupera la chiave da `/sdcard/magic_survival_key.txt`:
   ```bash
   adb pull /sdcard/magic_survival_key.txt
   ```

6. Usa la chiave per decrittare offline i salvataggi!

### Per Modificare Salvataggi (con chiave)

Una volta ottenuta la chiave, puoi:

1. Scaricare salvataggi dal dispositivo:
   ```bash
   adb pull /data/data/com.vkslrzm.Zombie/files/ saves/
   ```

2. Decrittarli con la chiave (crea uno script custom con pycryptodome)

3. Modificare i JSON decrittati

4. Ricrittarli con la stessa chiave

5. Ricaricarli sul dispositivo:
   ```bash
   adb push saves/* /data/data/com.vkslrzm.Zombie/files/
   ```

## ⚠️ Requisiti

### Software

- **Windows**: Windows 10/11
- **Python**: 3.8+
- **pip packages**:
  - `pycryptodome` (installato automaticamente)
  - `frida-tools` (installato da setup_frida.bat)

### Hardware/Dispositivo

- **Android**: 7.0+ (consigliato 9.0+)
- **Root**: Necessario per Frida e accesso a `/data/data/`
- **ADB**: Android Debug Bridge abilitato

### Opzionale

- **APKTool**: Per decompilare APK
- **JADX**: Per analizzare codice Java/Kotlin
- **Lucky Patcher**: Metodo alternativo (root required)
- **GameGuardian**: Per modding in-memory (root required)

## 🛡️ Sicurezza e Best Practices

### ⚠️ SEMPRE fare backup prima di modificare!

```bash
python save_manager.py  # Opzione 2: Backup
```

O manualmente:

```bash
adb pull /data/data/com.vkslrzm.Zombie/files/ backup_$(date +%Y%m%d)/
```

### Permessi Corretti

Dopo aver modificato file su Android, ripristina i permessi:

```bash
adb shell
su
cd /data/data/com.vkslrzm.Zombie/files/
chmod 660 *.json
chown u0_aXXX:u0_aXXX *.json  # Usa l'ID utente corretto
```

### Sincronizzazione Cloud

1. Disabilita sync prima di modificare
2. Modifica i salvataggi
3. Testa in locale che funzionino
4. Riabilita sync e forza upload

## 🐛 Troubleshooting

### Frida non si connette

```bash
# Verifica che frida-server sia in esecuzione
adb shell "ps | grep frida"

# Rilancia se necessario
adb shell "pkill frida-server"
adb shell "/data/local/tmp/frida-server &"
```

### Gioco non riconosce file modificati

- Verifica permessi (chmod/chown)
- Controlla che non ci siano valori impossibili
- Verifica integrità JSON (usa jsonlint.com)

### "Device not found"

```bash
# Abilita USB Debugging su Android
# Autorizza il computer sul dispositivo
adb devices
```

## 📚 Risorse Esterne

- [Frida Official](https://frida.re/)
- [Frida Codeshare](https://codeshare.frida.re/)
- [APKTool](https://ibotpeaches.github.io/Apktool/)
- [JADX](https://github.com/skylot/jadx)
- [ADB Tutorial](https://developer.android.com/studio/command-line/adb)

## ⚖️ Disclaimer

- Questi strumenti sono solo per scopi educativi e di ricerca
- Modificare salvataggi può violare i Termini di Servizio del gioco
- Usa solo su account personali
- Il root annulla la garanzia del dispositivo
- L'autore non è responsabile per ban, perdita dati o danni
- Rispetta le regole della community di gioco

## 📞 Supporto

Per problemi o domande:
- Leggi la guida completa: `GUIDA_MODDING_MAGIC_SURVIVAL.md`
- Controlla la sezione FAQ nella guida
- Verifica di aver seguito tutti i passaggi correttamente

## 📝 Changelog

### v1.0 (Ottobre 2025)
- Rilascio iniziale
- Script Frida completo con cattura chiave AES
- Save Manager interattivo
- Suite completa di analizzatori
- Guida dettagliata in italiano

---

**Buon Modding!**

*Alesx*


