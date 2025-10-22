#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Save Manager
Gestore salvataggi con backup e restore
Alesx
"""

import json
import shutil
import os
from pathlib import Path
from datetime import datetime

class SaveManager:
    def __init__(self, save_dir="files"):
        self.save_dir = Path(save_dir)
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
    
    def list_saves(self):
        """Lista tutti i file di salvataggio"""
        saves = list(self.save_dir.glob("*.json"))
        return sorted(saves)
    
    def backup_all(self):
        """Crea backup di tutti i salvataggi"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_folder = self.backup_dir / f"backup_{timestamp}"
        backup_folder.mkdir(exist_ok=True)
        
        count = 0
        for save_file in self.list_saves():
            dest = backup_folder / save_file.name
            shutil.copy2(save_file, dest)
            count += 1
        
        print(f"[OK] Backup creato: {backup_folder}")
        print(f"[OK] {count} file salvati")
        return backup_folder
    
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
    
    def list_backups(self):
        """Lista tutti i backup disponibili"""
        backups = sorted([d for d in self.backup_dir.iterdir() if d.is_dir()])
        return backups
    
    def export_to_device_format(self, output_dir="device_export"):
        """Prepara file per il trasferimento su dispositivo"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Copia tutti i file
        count = 0
        for save_file in self.list_saves():
            dest = output_path / save_file.name
            shutil.copy2(save_file, dest)
            count += 1
        
        # Crea README con istruzioni
        readme = output_path / "README_ITALIANO.txt"
        with open(readme, "w", encoding="utf-8") as f:
            f.write("="*60 + "\n")
            f.write("MAGIC SURVIVAL - ISTRUZIONI PER IL TRASFERIMENTO\n")
            f.write("Alesx\n")
            f.write("="*60 + "\n\n")
            f.write("COME TRASFERIRE I SALVATAGGI SUL DISPOSITIVO:\n\n")
            f.write("1. BACKUP ORIGINALE (IMPORTANTE!):\n")
            f.write("   - Prima di tutto, fai un backup dei salvataggi originali\n")
            f.write("   - Su Android, la cartella e' in:\n")
            f.write("     /data/data/com.vkslrzm.Zombie/files/\n\n")
            f.write("2. ACCESSO ROOT:\n")
            f.write("   - Serve accesso root o un file manager con permessi elevati\n")
            f.write("   - App consigliate: Root Explorer, Solid Explorer (con root)\n\n")
            f.write("3. TRASFERIMENTO:\n")
            f.write("   - Copia tutti i file .json da questa cartella\n")
            f.write("   - Incolla in /data/data/com.vkslrzm.Zombie/files/\n")
            f.write("   - Sostituisci i file esistenti\n\n")
            f.write("4. PERMESSI:\n")
            f.write("   - Assicurati che i permessi siano corretti\n")
            f.write("   - Owner: u0_aXXX (lo stesso degli altri file)\n")
            f.write("   - Permessi: rw-rw----\n\n")
            f.write("5. AVVIO GIOCO:\n")
            f.write("   - Chiudi completamente Magic Survival (force stop)\n")
            f.write("   - Riavvia il gioco\n")
            f.write("   - Verifica che le modifiche siano presenti\n\n")
            f.write("6. SINCRONIZZAZIONE CLOUD:\n")
            f.write("   - Vai nelle impostazioni del gioco\n")
            f.write("   - Usa la funzione di backup/sincronizzazione cloud\n")
            f.write("   - Il gioco caricher\xe0 i nuovi salvataggi sul cloud\n\n")
            f.write("NOTE:\n")
            f.write("- I file sono criptati con chiave del dispositivo\n")
            f.write("- Per modificarli serve un approccio avanzato (Frida, patching APK)\n")
            f.write("- Alternativa: usa un save editor su dispositivo rooted\n\n")
            f.write("="*60 + "\n")
        
        print(f"[OK] File preparati per il dispositivo in: {output_path}")
        print(f"[OK] {count} file esportati")
        print(f"[INFO] Leggi {readme} per le istruzioni complete")
        return output_path

def print_menu():
    print("\n" + "="*60)
    print("MAGIC SURVIVAL - SAVE MANAGER")
    print("Alesx")
    print("="*60)
    print("\n1. Lista salvataggi")
    print("2. Backup di tutti i salvataggi")
    print("3. Ripristina da backup")
    print("4. Lista backup disponibili")
    print("5. Esporta per dispositivo")
    print("6. Mostra informazioni file")
    print("0. Esci")
    print("\n" + "="*60)

def show_file_info(manager):
    """Mostra informazioni sui file di salvataggio"""
    print("\n" + "="*60)
    print("INFORMAZIONI FILE DI SALVATAGGIO")
    print("="*60 + "\n")
    
    saves = manager.list_saves()
    for save_file in saves:
        size = save_file.stat().st_size
        mtime = datetime.fromtimestamp(save_file.stat().st_mtime)
        
        with open(save_file, 'r') as f:
            content = f.read().strip()
        
        # Verifica se è JSON plain o criptato
        is_encrypted = True
        try:
            json.loads(content)
            is_encrypted = False
        except:
            pass
        
        status = "[CRIPTATO]" if is_encrypted else "[PLAIN]"
        print(f"{status} {save_file.name}")
        print(f"         Dimensione: {size} bytes")
        print(f"         Modificato: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        print()

def main():
    manager = SaveManager()
    
    while True:
        print_menu()
        choice = input("Scelta: ").strip()
        
        if choice == "0":
            print("\n[OK] Arrivederci!")
            break
        
        elif choice == "1":
            print("\n[LISTA SALVATAGGI]")
            saves = manager.list_saves()
            for i, save in enumerate(saves, 1):
                size = save.stat().st_size
                print(f"{i:2d}. {save.name:45s} ({size:6d} bytes)")
            print(f"\nTotale: {len(saves)} file")
        
        elif choice == "2":
            print("\n[BACKUP]")
            manager.backup_all()
        
        elif choice == "3":
            print("\n[RIPRISTINA DA BACKUP]")
            backups = manager.list_backups()
            if not backups:
                print("[INFO] Nessun backup disponibile")
                continue
            
            print("\nBackup disponibili:")
            for i, backup in enumerate(backups, 1):
                print(f"{i}. {backup.name}")
            
            idx = input("\nNumero backup da ripristinare (0 per annullare): ").strip()
            try:
                idx = int(idx)
                if idx > 0 and idx <= len(backups):
                    manager.restore_from_backup(backups[idx-1].name)
            except:
                print("[ERROR] Scelta non valida")
        
        elif choice == "4":
            print("\n[BACKUP DISPONIBILI]")
            backups = manager.list_backups()
            if not backups:
                print("[INFO] Nessun backup trovato")
            else:
                for i, backup in enumerate(backups, 1):
                    file_count = len(list(backup.glob("*.json")))
                    print(f"{i}. {backup.name} ({file_count} file)")
        
        elif choice == "5":
            print("\n[ESPORTA PER DISPOSITIVO]")
            manager.export_to_device_format()
        
        elif choice == "6":
            show_file_info(manager)
        
        else:
            print("\n[ERROR] Scelta non valida")
        
        input("\n[Premi INVIO per continuare]")

if __name__ == "__main__":
    main()


