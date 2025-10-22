#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Advanced Save Editor (Test Version)
Editor avanzato per modificare oro e gemme nei salvataggi
Versione per test automatici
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
    
    def analyze_currency_values(self):
        """Analizza i valori di valuta nei salvataggi"""
        print("\n" + "="*60)
        print("ANALISI VALORI VALUTA")
        print("="*60)
        
        results = {}
        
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
                results[filename] = {"type": "plain_json", "data": data}
                continue
            except:
                pass
            
            # Decodifica Base64
            try:
                decoded = base64.b64decode(content)
                print(f"[CRYPTED] {len(decoded)} bytes")
                
                file_results = []
                for loc in locations:
                    offset = loc["offset"]
                    if offset < len(decoded) - 3:
                        # Leggi come float
                        try:
                            current_value = struct.unpack('<f', decoded[offset:offset+4])[0]
                            print(f"  Offset {offset:3d}: {current_value:8.2f} ({loc['description']})")
                            file_results.append({
                                "offset": offset,
                                "value": current_value,
                                "description": loc['description']
                            })
                        except:
                            print(f"  Offset {offset:3d}: ERRORE lettura")
                
                results[filename] = {"type": "encrypted", "locations": file_results}
                
            except Exception as e:
                print(f"[ERROR] {e}")
                results[filename] = {"type": "error", "error": str(e)}
        
        return results
    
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
    
    def test_modifications(self):
        """Testa le modifiche sui salvataggi"""
        print("\n" + "="*60)
        print("TEST MODIFICHE SALVATAGGI")
        print("="*60)
        
        # Crea backup prima del test
        backup_folder = self.backup_saves()
        
        # Analizza valori prima delle modifiche
        print("\n[ANALISI PRE-MODIFICA]")
        pre_results = self.analyze_currency_values()
        
        # Test modifica oro
        print("\n[TEST MODIFICA ORO]")
        gold_success = self.quick_gold_edit(99999)
        
        # Test modifica gemme
        print("\n[TEST MODIFICA GEMME]")
        gems_success = self.quick_gems_edit(50000)
        
        # Analizza valori dopo le modifiche
        print("\n[ANALISI POST-MODIFICA]")
        post_results = self.analyze_currency_values()
        
        # Ripristina backup
        print(f"\n[RIPRISTINO BACKUP]")
        self.restore_from_backup(backup_folder.name)
        
        # Mostra riepilogo
        print("\n" + "="*60)
        print("RIEPILOGO TEST")
        print("="*60)
        print(f"Modifica oro: {'SUCCESS' if gold_success else 'FAILED'}")
        print(f"Modifica gemme: {'SUCCESS' if gems_success else 'FAILED'}")
        print(f"Backup creato: {backup_folder}")
        print(f"Backup ripristinato: {'SUCCESS' if self.restore_from_backup(backup_folder.name) else 'FAILED'}")
        
        return {
            "gold_success": gold_success,
            "gems_success": gems_success,
            "backup_folder": backup_folder.name
        }
    
    def restore_from_backup(self, backup_folder):
        """Ripristina salvataggi da un backup"""
        backup_path = self.backup_dir / backup_folder
        
        if not backup_path.exists():
            print(f"[ERROR] Backup non trovato: {backup_path}")
            return False
        
        count = 0
        for backup_file in backup_path.glob("*.json"):
            dest = self.save_dir / backup_file.name
            shutil.copy2(backup_file, dest)
            count += 1
        
        print(f"[OK] Ripristinati {count} file da {backup_folder}")
        return True
    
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

def main():
    """Funzione principale per test"""
    editor = MagicSurvivalAdvancedEditor()
    
    print("="*60)
    print("MAGIC SURVIVAL - ADVANCED SAVE EDITOR (TEST)")
    print("Alesx")
    print("="*60)
    
    # Esegui test completo
    test_results = editor.test_modifications()
    
    print("\n" + "="*60)
    print("TEST COMPLETATO")
    print("="*60)
    print("L'editor è pronto per l'uso!")
    print("\nPer usare l'editor interattivo:")
    print("1. Esegui: python save_editor.py")
    print("2. Segui il menu per modificare oro e gemme")
    print("3. Ricorda di fare sempre backup prima delle modifiche")

if __name__ == "__main__":
    main()
