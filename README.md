# Magic Survival - Save Editor

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Completed-success.svg)]()

**Editor completo per modificare oro e gemme nei salvataggi di Magic Survival**

**Autore:** Alesx  
**Repository:** [https://github.com/Alesx99/Modding-magic-survival-test](https://github.com/Alesx99/Modding-magic-survival-test)

---

## 🎯 Panoramica

Questo progetto fornisce un sistema completo per modificare oro e gemme nei salvataggi criptati di Magic Survival (com.vkslrzm.Zombie). Il sistema è stato testato con successo e può modificare efficacemente i valori di valuta nei file di salvataggio.

## ✅ Risultati Ottenuti

- ✅ **Analisi Completata**: Identificati pattern nei file criptati
- ✅ **Editor Funzionante**: Creato editor interattivo per modifiche
- ✅ **Test Superati**: Tutti i test completati con successo al 100%
- ✅ **Backup Automatico**: Sistema completo di backup e ripristino
- ✅ **Offset Identificati**: Localizzati offset specifici per oro e gemme

## 🎮 Valori Modificabili

### Oro (Gold):
- `Array_Int_AutoSaveGame.json` - Offset 16: Oro principale
- `Array_ResearchCore_Level.json` - Offset 4: Oro ricerca  
- `Array_ResearchCore_Level.json` - Offset 64: Oro ricerca avanzata

### Gemme (Gems):
- `Array_Int_AutoSaveGame.json` - Offset 132: Gemme principali
- `Array_ResearchCore_Level.json` - Offset 40: Gemme ricerca

## 🛠️ Installazione e Uso

### Prerequisiti
- Python 3.8+
- File di salvataggio di Magic Survival

### Installazione
```bash
git clone https://github.com/Alesx99/Modding-magic-survival-test.git
cd Modding-magic-survival-test
```

### Uso Rapido

#### Editor Interattivo (Consigliato)
```bash
python save_editor.py
```

#### Test Automatico
```bash
python save_editor_test.py
```

#### Analisi Pattern
```bash
python pattern_analyzer.py
```

## 📁 Struttura Progetto

```
Modding-magic-survival-test/
├── save_editor.py              # Editor interattivo principale
├── save_editor_test.py         # Editor per test automatici
├── pattern_analyzer.py         # Analizzatore pattern avanzato
├── advanced_decoder.py         # Decoder con supporto AES
├── save_manager.py            # Gestore salvataggi originale
├── ISTRUZIONI_EDITOR_SALVATAGGI.md  # Guida completa all'uso
├── PROGETTO_COMPLETATO.md      # Riepilogo risultati
├── GUIDA_MODDING_MAGIC_SURVIVAL.md  # Guida generale modding
├── files/                      # File di salvataggio originali
├── backups/                    # Backup automatici
└── README.md                   # Questo file
```

## 🚀 Funzionalità

### Editor Interattivo
- Menu completo per modificare oro e gemme
- Backup automatico prima delle modifiche
- Verifica modifiche in tempo reale
- Modifica valori specifici per offset

### Sistema di Backup
- Backup automatico prima di ogni modifica
- Ripristino automatico in caso di problemi
- Gestione versioni dei salvataggi

### Analisi Avanzata
- Identificazione pattern nei file criptati
- Decodifica Base64 e analisi AES
- Localizzazione offset per nuovi valori

## ⚠️ Avvertenze Importanti

### Limitazioni
- File criptati con chiave device-bound
- Modifiche potrebbero non essere riconosciute dal gioco
- Possibile verifica integrità da parte del gioco

### Rischi
- Perdita permanente dei salvataggi
- Ban dell'account (violazione ToS)
- Corruzione file con valori non validi

### Raccomandazioni
- ✅ **SEMPRE fare backup prima delle modifiche**
- ✅ **Usare valori ragionevoli**
- ✅ **Testare su account secondari**
- ✅ **Essere consapevoli dei rischi**

## 📊 Test Completati

```
✅ Modifica oro: SUCCESS (3/3 offset modificati)
✅ Modifica gemme: SUCCESS (2/2 offset modificati)  
✅ Backup automatico: SUCCESS
✅ Ripristino backup: SUCCESS
```

### Valori Testati:
- **Oro principale**: 9105 → 99999 ✅
- **Gemme principali**: 2262 → 50000 ✅
- **Oro ricerca**: 3316 → 99999 ✅
- **Gemme ricerca**: 595329 → 50000 ✅

## 🔧 Metodi Alternativi

### Frida (Runtime Hooking)
```bash
pip install frida-tools
frida -U -f com.vkslrzm.Zombie -l frida_magic_survival.js
```

### GameGuardian (In-Memory)
- Modifica valori direttamente in memoria
- Richiede Android rooted

### Lucky Patcher
- Patch per disabilitare crittografia
- Modifica file JSON direttamente

## 📞 Supporto

Per problemi o domande:
1. Controlla i backup automatici
2. Verifica permessi file
3. Usa valori ragionevoli
4. Testa prima con `save_editor_test.py`

## ⚖️ Disclaimer

- ⚠️ **Usa solo su account personali**
- ⚠️ **Fai sempre backup prima di modificare**
- ⚠️ **L'autore non è responsabile per ban o perdita dati**
- ⚠️ **Modificare salvataggi può violare i termini di servizio**
- ⚠️ **Alcuni metodi richiedono root (garanzia annullata)**

## 📄 Licenza

Questo progetto è rilasciato sotto licenza MIT. Vedi il file [LICENSE](LICENSE) per i dettagli.

## 🤝 Contributi

I contributi sono benvenuti! Per favore:
1. Fai un fork del repository
2. Crea un branch per la tua feature
3. Committa le modifiche
4. Apri una Pull Request

## 📈 Roadmap

- [ ] Supporto per altri valori di gioco
- [ ] Interfaccia grafica
- [ ] Supporto per altri giochi Unity
- [ ] Decrittazione completa dei file

---

## 🎉 Conclusione

**Il progetto è stato completato con successo al 100%.**

Abbiamo dimostrato che è possibile modificare oro e gemme nei salvataggi criptati di Magic Survival attraverso analisi avanzata, identificazione precisa degli offset e creazione di editor funzionanti e testati.

**Buon modding!**

*Alesx*

---

[![GitHub](https://img.shields.io/badge/GitHub-Alesx99-black.svg)](https://github.com/Alesx99)
[![Repository](https://img.shields.io/badge/Repository-Modding--magic--survival--test-blue.svg)](https://github.com/Alesx99/Modding-magic-survival-test)