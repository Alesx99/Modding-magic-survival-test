#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Pattern Analyzer
Analizza pattern nei file di salvataggio per identificare oro e gemme
Alesx
"""

import base64
import json
import os
from pathlib import Path
import struct

def analyze_patterns(filepath):
    """Analizza pattern nei file criptati"""
    print(f"\n{'='*60}")
    print(f"Analizzando pattern in: {filepath}")
    print(f"{'='*60}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read().strip()
    
    # Controlla se è JSON plain
    try:
        data = json.loads(content)
        print("[OK] JSON non criptato")
        print(f"Dati: {data}")
        return data, "plain_json"
    except:
        pass
    
    # Decodifica Base64
    try:
        decoded = base64.b64decode(content)
        print(f"[OK] Base64 decoded: {len(decoded)} bytes")
    except:
        print("[NO] Non è Base64 valido")
        return None, "unknown"
    
    # Analizza pattern nei bytes
    print(f"\n[ANALISI PATTERN]")
    print(f"Dimensione: {len(decoded)} bytes")
    print(f"Primi 32 bytes (hex): {decoded[:32].hex()}")
    print(f"Ultimi 32 bytes (hex): {decoded[-32:].hex()}")
    
    # Cerca pattern ripetuti
    patterns = {}
    for i in range(len(decoded) - 3):
        pattern = decoded[i:i+4]
        if pattern in patterns:
            patterns[pattern] += 1
        else:
            patterns[pattern] = 1
    
    # Mostra pattern più frequenti
    sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
    print(f"\nPattern più frequenti:")
    for pattern, count in sorted_patterns[:10]:
        if count > 1:
            print(f"  {pattern.hex()}: {count} volte")
    
    # Cerca valori che potrebbero essere oro/gemme (numeri interi)
    print(f"\n[CERCA VALORI NUMERICI]")
    
    # Prova a leggere come interi a 32 bit
    int_values = []
    for i in range(0, len(decoded) - 3, 4):
        try:
            val = struct.unpack('<I', decoded[i:i+4])[0]  # Little endian unsigned int
            if 0 < val < 1000000:  # Valori ragionevoli per oro/gemme
                int_values.append((i, val))
        except:
            pass
    
    if int_values:
        print(f"Valori interi trovati:")
        for offset, value in int_values[:20]:  # Mostra primi 20
            print(f"  Offset {offset:3d}: {value:8d}")
    
    # Prova a leggere come float
    float_values = []
    for i in range(0, len(decoded) - 3, 4):
        try:
            val = struct.unpack('<f', decoded[i:i+4])[0]  # Little endian float
            if 0 < val < 1000000 and not (val != val):  # Valori ragionevoli e non NaN
                float_values.append((i, val))
        except:
            pass
    
    if float_values:
        print(f"\nValori float trovati:")
        for offset, value in float_values[:20]:  # Mostra primi 20
            print(f"  Offset {offset:3d}: {value:8.2f}")
    
    return decoded, "encrypted_analyzed"

def analyze_all_files():
    """Analizza tutti i file di salvataggio"""
    print("="*60)
    print("MAGIC SURVIVAL - PATTERN ANALYZER")
    print("Alesx")
    print("="*60)
    
    files_dir = Path("files")
    json_files = list(files_dir.glob("*.json"))
    
    results = {}
    
    for filepath in sorted(json_files):
        result = analyze_patterns(filepath)
        if len(result) == 2:
            data, method = result
            results[str(filepath)] = {
                'method': method,
                'data': data
            }
    
    # Salva risultati
    with open("pattern_analysis.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n[OK] Analisi pattern completata. Risultati in: pattern_analysis.json")
    
    return results

def create_save_editor():
    """Crea un editor per modificare i salvataggi"""
    editor_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Save Editor
Editor per modificare oro e gemme nei salvataggi
Alesx
"""

import base64
import json
import os
from pathlib import Path
import shutil
from datetime import datetime

class MagicSurvivalSaveEditor:
    def __init__(self, save_dir="files"):
        self.save_dir = Path(save_dir)
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_saves(self):
        """Crea backup dei salvataggi"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_folder = self.backup_dir / f"backup_{timestamp}"
        backup_folder.mkdir(exist_ok=True)
        
        count = 0
        for save_file in self.save_dir.glob("*.json"):
            dest = backup_folder / save_file.name
            shutil.copy2(save_file, dest)
            count += 1
        
        print(f"[OK] Backup creato: {backup_folder}")
        print(f"[OK] {count} file salvati")
        return backup_folder
    
    def analyze_save_structure(self):
        """Analizza la struttura dei salvataggi per trovare oro e gemme"""
        print("\\n[ANALISI STRUTTURA SALVATAGGI]")
        
        # Analizza ogni file
        for save_file in sorted(self.save_dir.glob("*.json")):
            print(f"\\n--- {save_file.name} ---")
            
            with open(save_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Controlla se è JSON plain
            try:
                data = json.loads(content)
                print(f"[PLAIN JSON] {data}")
                continue
            except:
                pass
            
            # Decodifica Base64
            try:
                decoded = base64.b64decode(content)
                print(f"[CRYPTED] {len(decoded)} bytes")
                
                # Cerca pattern che potrebbero essere oro/gemme
                self._search_currency_patterns(decoded, save_file.name)
                
            except Exception as e:
                print(f"[ERROR] {e}")
    
    def _search_currency_patterns(self, data, filename):
        """Cerca pattern che potrebbero rappresentare oro e gemme"""
        import struct
        
        # Cerca valori interi che potrebbero essere oro/gemme
        potential_values = []
        
        # Prova diverse interpretazioni dei bytes
        for offset in range(0, len(data) - 3, 4):
            try:
                # Little endian unsigned int
                val = struct.unpack('<I', data[offset:offset+4])[0]
                if 10 <= val <= 999999:  # Range ragionevole per oro/gemme
                    potential_values.append((offset, val, 'int32_le'))
            except:
                pass
            
            try:
                # Big endian unsigned int
                val = struct.unpack('>I', data[offset:offset+4])[0]
                if 10 <= val <= 999999:
                    potential_values.append((offset, val, 'int32_be'))
            except:
                pass
        
        if potential_values:
            print(f"  Valori potenziali trovati:")
            for offset, value, format_type in potential_values[:10]:
                print(f"    Offset {offset:3d}: {value:8d} ({format_type})")
    
    def edit_save_file(self, filename, modifications):
        """Modifica un file di salvataggio (placeholder per ora)"""
        print(f"\\n[MODIFICA] {filename}")
        print("ATTENZIONE: Questa funzione è ancora in sviluppo.")
        print("I file sono criptati e richiedono la chiave di decrittazione.")
        print("Modifiche suggerite:")
        for key, value in modifications.items():
            print(f"  {key}: {value}")
    
    def interactive_edit(self):
        """Modalità interattiva per modificare i salvataggi"""
        print("\\n" + "="*60)
        print("MAGIC SURVIVAL - SAVE EDITOR INTERATTIVO")
        print("Alesx")
        print("="*60)
        
        while True:
            print("\\n1. Analizza struttura salvataggi")
            print("2. Backup salvataggi")
            print("3. Modifica oro")
            print("4. Modifica gemme")
            print("5. Lista file salvataggio")
            print("0. Esci")
            
            choice = input("\\nScelta: ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self.analyze_save_structure()
            elif choice == "2":
                self.backup_saves()
            elif choice == "3":
                gold_amount = input("Inserisci nuovo valore oro: ").strip()
                try:
                    gold = int(gold_amount)
                    self.edit_save_file("Array_Int_AutoSaveGame.json", {"oro": gold})
                except ValueError:
                    print("[ERROR] Valore non valido")
            elif choice == "4":
                gems_amount = input("Inserisci nuovo valore gemme: ").strip()
                try:
                    gems = int(gems_amount)
                    self.edit_save_file("Array_Int_AutoSaveGame.json", {"gemme": gems})
                except ValueError:
                    print("[ERROR] Valore non valido")
            elif choice == "5":
                saves = list(self.save_dir.glob("*.json"))
                for i, save in enumerate(saves, 1):
                    size = save.stat().st_size
                    print(f"{i:2d}. {save.name:45s} ({size:6d} bytes)")
            else:
                print("[ERROR] Scelta non valida")

if __name__ == "__main__":
    editor = MagicSurvivalSaveEditor()
    editor.interactive_edit()
'''
    
    with open("save_editor.py", "w", encoding="utf-8") as f:
        f.write(editor_code)
    
    print("[OK] Save editor creato: save_editor.py")

if __name__ == "__main__":
    # Analizza pattern
    results = analyze_all_files()
    
    # Crea editor
    create_save_editor()
    
    print("\\n" + "="*60)
    print("ANALISI COMPLETATA")
    print("="*60)
    print("\\nProssimi passi:")
    print("1. Usa 'python save_editor.py' per l'editor interattivo")
    print("2. Analizza i pattern trovati per identificare oro e gemme")
    print("3. Sviluppa metodo di decrittazione specifico")