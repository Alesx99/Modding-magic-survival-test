# Magic Survival - Guida Completa al Modding dei Salvataggi

**Autore:** Alesx  
**Data:** Ottobre 2025  
**Gioco:** Magic Survival (com.vkslrzm.Zombie)

---

## 📋 Indice

1. [Introduzione](#introduzione)
2. [Analisi del Sistema di Salvataggio](#analisi-del-sistema-di-salvataggio)
3. [Metodi di Modding](#metodi-di-modding)
4. [Metodo 1: Frida (Consigliato)](#metodo-1-frida-consigliato)
5. [Metodo 2: Lucky Patcher](#metodo-2-lucky-patcher)
6. [Metodo 3: APK Modding](#metodo-3-apk-modding)
7. [Trasferimento e Sincronizzazione Cloud](#trasferimento-e-sincronizzazione-cloud)
8. [FAQ e Risoluzione Problemi](#faq-e-risoluzione-problemi)

---

## Introduzione

Magic Survival utilizza un sistema di crittografia forte per i salvataggi. I file sono:
- **Formato**: Base64 + AES encryption
- **Chiave**: Generata dal dispositivo (device-bound)
- **Posizione**: `/data/data/com.vkslrzm.Zombie/files/`

### File Principali

- `Array_Int_AutoSaveGame.json` - Salvataggio automatico (numeri interi)
- `Array_Float_AutoSaveGame.json` - Salvataggio automatico (numeri decimali)
- `List_GlobalValue.json` - Valori globali di gioco
- `List_ArtifactObtain_AutoSave.json` - Artefatti ottenuti
- `Array_ResearchCore_Level.json` - Livelli ricerca

---

## Analisi del Sistema di Salvataggio

### Struttura File

```
com.vkslrzm.Zombie/
├── files/
│   ├── Array_*.json (salvataggi principali - CRIPTATI)
│   ├── List_*.json (liste e dati - CRIPTATI)
│   └── List_FirstValue.json (PLAIN - unico non criptato)
├── cache/
└── il2cpp/ (metadata Unity)
```

### Tipo di Crittografia

- **Algoritmo**: AES-128 o AES-256 (CBC mode)
- **Chiave**: Derivata da SystemInfo del dispositivo Android
- **IV**: Embedded nei dati o derivato dalla chiave
- **Encoding**: Base64 dopo encryption

**Importante**: La chiave è legata al dispositivo, quindi i file non possono essere modificati offline e poi trasferiti.

---

## Metodi di Modding

### 🔴 Metodo 1: Frida (Runtime Hooking) - **CONSIGLIATO**

**Requisiti**:
- Dispositivo Android (root consigliato ma non obbligatorio)
- Frida installato su PC
- Frida Server su Android
- Python 3.x

**Vantaggi**:
- Non modifica l'APK
- Funziona in runtime
- Permette di intercettare save/load

**Procedura**:

1. **Installa Frida su PC**:
```bash
pip install frida-tools
```

2. **Scarica Frida Server** per Android dal [sito ufficiale](https://github.com/frida/frida/releases)

3. **Installa Frida Server su Android**:
```bash
adb push frida-server /data/local/tmp/
adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "/data/local/tmp/frida-server &"
```

4. **Script Frida per intercettare salvataggi** (vedi `frida_magic_survival.js`)

5. **Esegui lo script**:
```bash
frida -U -f com.vkslrzm.Zombie -l frida_magic_survival.js
```

---

### 🟡 Metodo 2: Lucky Patcher

**Requisiti**:
- Android rooted
- Lucky Patcher installato

**Procedura**:

1. Installa Lucky Patcher
2. Trova Magic Survival nella lista
3. Seleziona "Patch to Android"
4. Scegli "Custom Patch"
5. Cerca metodi relativi a encryption/save
6. Prova a disabilitare la crittografia

**Nota**: Metodo trial-and-error, non sempre funziona.

---

### 🟢 Metodo 3: APK Modding (Avanzato)

**Requisiti**:
- APKTool
- Jadx o JD-GUI
- Conoscenza di smali/Java
- Firma APK (keystore)

**Procedura**:

1. **Decompila APK**:
```bash
apktool d MagicSurvival.apk
```

2. **Analizza codice**:
   - Cerca classi relative a SaveManager, FileIO, Encryption
   - Identifica metodi `encrypt()` e `decrypt()`
   - Trova la chiave di crittografia

3. **Modifica**:
   - Rimuovi chiamate a encryption
   - Salva dati in plain JSON
   - O estrai la chiave e usala nel tuo script

4. **Ricompila**:
```bash
apktool b MagicSurvival -o MagicSurvival_mod.apk
```

5. **Firma APK**:
```bash
jarsigner -keystore my-key.keystore MagicSurvival_mod.apk alias_name
```

---

## Metodo 4: GameGuardian (In-Memory Editing)

**Requisiti**:
- Android rooted
- GameGuardian installato

**Procedura**:

1. Installa GameGuardian
2. Avvia Magic Survival
3. Apri GameGuardian (icona flottante)
4. Cerca valori in memoria:
   - Oro
   - Esperienza
   - Livello abilità
5. Modifica i valori
6. Salva il gioco normalmente

**Nota**: Le modifiche sono temporanee finché non salvi nel gioco.

---

## Trasferimento e Sincronizzazione Cloud

### Backup dei Salvataggi Originali

**SEMPRE** prima di modificare:

```bash
adb pull /data/data/com.vkslrzm.Zombie/files/ backup_originale/
```

### Trasferimento File Modificati

```bash
adb push modified_files/* /data/data/com.vkslrzm.Zombie/files/
```

### Correzione Permessi

```bash
adb shell
su
cd /data/data/com.vkslrzm.Zombie/files/
chmod 660 *.json
chown u0_aXXX:u0_aXXX *.json  # Sostituisci XXX con ID corretto
```

### Sincronizzazione Cloud

1. Apri Magic Survival
2. Vai in Impostazioni
3. Seleziona "Cloud Save" o "Backup"
4. Il gioco carica i salvataggi sul cloud

**Attenzione**: Alcuni giochi verificano l'integrità. Se le modifiche sono troppo evidenti (valori impossibili), potrebbero essere rifiutate.

---

## Script di Supporto

### Save Manager Python

Usa lo script `save_manager.py` per:
- Backup automatici
- Gestione salvataggi
- Esportazione per dispositivo

```bash
python save_manager.py
```

### Frida Script (Avanzato)

Crea `frida_magic_survival.js`:

```javascript
Java.perform(function() {
    console.log("[*] Magic Survival - Frida Hook Active");
    
    // Cerca classe di gestione salvataggi
    var saveClasses = Java.enumerateLoadedClassesSync().filter(function(className) {
        return className.toLowerCase().indexOf("save") !== -1 || 
               className.toLowerCase().indexOf("file") !== -1;
    });
    
    console.log("[*] Possibili classi di salvataggio:");
    saveClasses.forEach(function(cls) {
        console.log("    - " + cls);
    });
    
    // Hook generico su FileWriter/FileReader
    try {
        var FileWriter = Java.use("java.io.FileWriter");
        FileWriter.write.overload('java.lang.String').implementation = function(data) {
            console.log("[*] FileWriter.write() intercettato:");
            console.log("    Dati: " + data.substring(0, 200));
            return this.write(data);
        };
    } catch(e) {
        console.log("[!] FileWriter hook fallito: " + e);
    }
    
    // Hook su Base64 decode
    try {
        var Base64 = Java.use("android.util.Base64");
        Base64.decode.overload('[B', 'int').implementation = function(data, flags) {
            var result = this.decode(data, flags);
            console.log("[*] Base64.decode() chiamato");
            console.log("    Input length: " + data.length);
            console.log("    Output length: " + result.length);
            return result;
        };
    } catch(e) {}
});
```

---

## FAQ e Risoluzione Problemi

### Q: I file modificati non vengono riconosciuti dal gioco

**A**: La crittografia è device-bound. Devi modificare i file direttamente sul dispositivo usando Frida o GameGuardian.

### Q: Il gioco rileva le modifiche e resetta i salvataggi

**A**: 
- Verifica che i permessi siano corretti
- Non usare valori impossibili (es. livello 99999)
- Alcuni giochi hanno checksum - cerca e disabilita la verifica

### Q: Come trovo la chiave di crittografia?

**A**: 
1. Decompila APK con jadx
2. Cerca "encrypt", "decrypt", "AES", "key"
3. Analizza il codice per capire come viene generata
4. Usa Frida per loggarla in runtime

### Q: Posso modificare i salvataggi offline?

**A**: No, la chiave è legata al dispositivo. Devi modificare sul dispositivo stesso o estrarre la chiave.

### Q: Il cloud sovrascrive le mie modifiche

**A**: 
1. Disabilita sincronizzazione cloud prima di modificare
2. Modifica i salvataggi
3. Riabilita cloud e forza upload

---

## ⚠️ Disclaimer

- Modificare i salvataggi può violare i termini di servizio
- Usa solo su account personali
- Fai sempre backup prima di modificare
- L'autore non è responsabile per ban o perdita dati
- Alcuni metodi richiedono root (garanzia annullata)

---

## 🔗 Link Utili

- [Frida](https://frida.re/)
- [APKTool](https://ibotpeaches.github.io/Apktool/)
- [Lucky Patcher](https://www.luckypatchers.com/)
- [GameGuardian](https://gameguardian.net/)
- [JADX](https://github.com/skylot/jadx)

---

## 📝 Note Finali

La modifica dei salvataggi di Magic Survival richiede un approccio on-device a causa della crittografia device-bound. Il metodo più affidabile è usare **Frida** o **GameGuardian** per modificare i valori in memoria durante il gioco.

Se vuoi modifiche permanenti, dovrai:
1. Usare Frida per intercettare e modificare i salvataggi al volo
2. Oppure creare un mod APK che disabiliti completamente la crittografia

**Buon modding!**

*Alesx*


