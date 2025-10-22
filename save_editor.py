#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Advanced Save Editor
Editor avanzato per modificare oro e gemme nei salvataggi
Basato sull'analisi dei pattern dei file criptati
Alesx
"""

import base64
import json
import os
import struct
from pathlib import Path
import shutil
from datetime import datetime

class MagicSurvivalAdvancedEditor:
    def __init__(self, save_dir="files"):
        self.save_dir = Path(save_dir)
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
        
        # Valori identificati dall'analisi pattern
        self.potential_currency_locations = {
            "Array_Int_AutoSaveGame.json": [
                {"offset": 16, "value": 9105.74, "description": "Possibile oro principale"},
                {"offset": 132, "value": 2262.09, "description": "Possibile gemme"},
                {"offset": 188, "value": 187.88, "description": "Possibile oro secondario"},
                {"offset": 216, "value": 90.90, "description": "Possibile gemme secondarie"}
            ],
            "Array_Float_AutoSaveGame.json": [
                {"offset": 88, "value": 0.15, "description": "Possibile moltiplicatore oro"},
                {"offset": 112, "value": 3451.94, "description": "Possibile oro float"},
            ],
            "Array_ResearchCore_Level.json": [
                {"offset": 4, "value": 3316.50, "description": "Possibile oro ricerca"},
                {"offset": 40, "value": 595329.31, "description": "Possibile gemme ricerca"},
                {"offset": 64, "value": 8046.98, "description": "Possibile oro ricerca avanzata"}
            ]
        }
    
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
    
    def analyze_currency_values(self):
        """Analizza i valori di valuta nei salvataggi"""
        print("\n" + "="*60)
        print("ANALISI VALORI VALUTA")
        print("="*60)
        
        for filename, locations in self.potential_currency_locations.items():
            filepath = self.save_dir / filename
            
            if not filepath.exists():
                continue
                
            print(f"\n--- {filename} ---")
            
            with open(filepath, 'r', encoding='utf-8') as f:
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
                
                for loc in locations:
                    offset = loc["offset"]
                    if offset < len(decoded) - 3:
                        # Leggi come float
                        try:
                            current_value = struct.unpack('<f', decoded[offset:offset+4])[0]
                            print(f"  Offset {offset:3d}: {current_value:8.2f} ({loc['description']})")
                        except:
                            print(f"  Offset {offset:3d}: ERRORE lettura")
                
            except Exception as e:
                print(f"[ERROR] {e}")
    
    def modify_currency_value(self, filename, offset, new_value):
        """Modifica un valore di valuta specifico"""
        filepath = self.save_dir / filename
        
        if not filepath.exists():
            print(f"[ERROR] File non trovato: {filename}")
            return False
        
        print(f"\n[MODIFICA] {filename}")
        print(f"Offset: {offset}")
        print(f"Nuovo valore: {new_value}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        
        # Controlla se è JSON plain
        try:
            data = json.loads(content)
            print("[ERROR] File è JSON plain, non può essere modificato con questo metodo")
            return False
        except:
            pass
        
        # Decodifica Base64
        try:
            decoded = base64.b64decode(content)
            print(f"[OK] File decodificato: {len(decoded)} bytes")
        except Exception as e:
            print(f"[ERROR] Errore decodifica Base64: {e}")
            return False
        
        # Verifica offset
        if offset >= len(decoded) - 3:
            print(f"[ERROR] Offset {offset} troppo grande per file di {len(decoded)} bytes")
            return False
        
        # Leggi valore corrente
        try:
            current_value = struct.unpack('<f', decoded[offset:offset+4])[0]
            print(f"[INFO] Valore corrente: {current_value}")
        except Exception as e:
            print(f"[ERROR] Errore lettura valore corrente: {e}")
            return False
        
        # Modifica valore
        try:
            new_bytes = struct.pack('<f', float(new_value))
            decoded = decoded[:offset] + new_bytes + decoded[offset+4:]
            print(f"[OK] Valore modificato da {current_value} a {new_value}")
        except Exception as e:
            print(f"[ERROR] Errore modifica valore: {e}")
            return False
        
        # Ricodifica Base64
        try:
            new_content = base64.b64encode(decoded).decode('utf-8')
            
            # Salva file modificato
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"[OK] File salvato: {filename}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Errore salvataggio: {e}")
            return False
    
    def quick_gold_edit(self, amount):
        """Modifica rapida dell'oro"""
        print(f"\n[MODIFICA RAPIDA ORO] {amount}")
        
        # Prova i principali offset identificati per l'oro
        gold_offsets = [
            ("Array_Int_AutoSaveGame.json", 16, "Oro principale"),
            ("Array_ResearchCore_Level.json", 4, "Oro ricerca"),
            ("Array_ResearchCore_Level.json", 64, "Oro ricerca avanzata")
        ]
        
        success_count = 0
        for filename, offset, description in gold_offsets:
            if self.modify_currency_value(filename, offset, amount):
                print(f"[SUCCESS] {description} modificato")
                success_count += 1
            else:
                print(f"[FAILED] {description} non modificato")
        
        print(f"\n[RIEPILOGO] {success_count}/{len(gold_offsets)} modifiche riuscite")
        return success_count > 0
    
    def quick_gems_edit(self, amount):
        """Modifica rapida delle gemme"""
        print(f"\n[MODIFICA RAPIDA GEMME] {amount}")
        
        # Prova i principali offset identificati per le gemme
        gem_offsets = [
            ("Array_Int_AutoSaveGame.json", 132, "Gemme principali"),
            ("Array_ResearchCore_Level.json", 40, "Gemme ricerca")
        ]
        
        success_count = 0
        for filename, offset, description in gem_offsets:
            if self.modify_currency_value(filename, offset, amount):
                print(f"[SUCCESS] {description} modificato")
                success_count += 1
            else:
                print(f"[FAILED] {description} non modificato")
        
        print(f"\n[RIEPILOGO] {success_count}/{len(gem_offsets)} modifiche riuscite")
        return success_count > 0
    
    def interactive_menu(self):
        """Menu interattivo principale"""
        while True:
            print("\n" + "="*60)
            print("MAGIC SURVIVAL - ADVANCED SAVE EDITOR")
            print("Alesx")
            print("="*60)
            print("\n1. Analizza valori valuta")
            print("2. Backup salvataggi")
            print("3. Modifica oro rapido")
            print("4. Modifica gemme rapido")
            print("5. Modifica valore specifico")
            print("6. Lista file salvataggio")
            print("7. Verifica modifiche")
            print("0. Esci")
            
            choice = input("\nScelta: ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self.analyze_currency_values()
            elif choice == "2":
                self.backup_saves()
            elif choice == "3":
                try:
                    amount = float(input("Inserisci nuovo valore oro: "))
                    self.quick_gold_edit(amount)
                except ValueError:
                    print("[ERROR] Valore non valido")
            elif choice == "4":
                try:
                    amount = float(input("Inserisci nuovo valore gemme: "))
                    self.quick_gems_edit(amount)
                except ValueError:
                    print("[ERROR] Valore non valido")
            elif choice == "5":
                self.custom_edit_menu()
            elif choice == "6":
                self.list_save_files()
            elif choice == "7":
                self.verify_changes()
            else:
                print("[ERROR] Scelta non valida")
            
            input("\n[Premi INVIO per continuare]")
    
    def custom_edit_menu(self):
        """Menu per modifiche personalizzate"""
        print("\n" + "="*40)
        print("MODIFICA PERSONALIZZATA")
        print("="*40)
        
        # Mostra file disponibili
        files = list(self.potential_currency_locations.keys())
        for i, filename in enumerate(files, 1):
            print(f"{i}. {filename}")
        
        try:
            file_choice = int(input("\nScegli file (numero): ")) - 1
            if file_choice < 0 or file_choice >= len(files):
                print("[ERROR] Scelta non valida")
                return
            
            filename = files[file_choice]
            locations = self.potential_currency_locations[filename]
            
            print(f"\nOffset disponibili per {filename}:")
            for i, loc in enumerate(locations, 1):
                print(f"{i}. Offset {loc['offset']:3d} - {loc['description']}")
            
            offset_choice = int(input("\nScegli offset (numero): ")) - 1
            if offset_choice < 0 or offset_choice >= len(locations):
                print("[ERROR] Scelta non valida")
                return
            
            offset = locations[offset_choice]["offset"]
            new_value = float(input("Inserisci nuovo valore: "))
            
            self.modify_currency_value(filename, offset, new_value)
            
        except (ValueError, IndexError):
            print("[ERROR] Input non valido")
    
    def list_save_files(self):
        """Lista tutti i file di salvataggio"""
        print("\n" + "="*40)
        print("FILE DI SALVATAGGIO")
        print("="*40)
        
        saves = list(self.save_dir.glob("*.json"))
        for i, save in enumerate(saves, 1):
            size = save.stat().st_size
            mtime = datetime.fromtimestamp(save.stat().st_mtime)
            print(f"{i:2d}. {save.name:45s} ({size:6d} bytes)")
            print(f"     Modificato: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
    
    def verify_changes(self):
        """Verifica le modifiche effettuate"""
        print("\n" + "="*40)
        print("VERIFICA MODIFICHE")
        print("="*40)
        
        self.analyze_currency_values()

def main():
    """Funzione principale"""
    editor = MagicSurvivalAdvancedEditor()
    
    print("="*60)
    print("MAGIC SURVIVAL - ADVANCED SAVE EDITOR")
    print("Alesx")
    print("="*60)
    print("\nATTENZIONE:")
    print("- Questo editor modifica i file di salvataggio criptati")
    print("- Fai sempre un backup prima di modificare")
    print("- Le modifiche potrebbero non essere riconosciute dal gioco")
    print("- Usa solo su account personali")
    
    input("\n[Premi INVIO per continuare]")
    
    editor.interactive_menu()

if __name__ == "__main__":
    main()