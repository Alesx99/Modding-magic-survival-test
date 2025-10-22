#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Decrypt Save Files with Extracted Key
Usa questo script dopo aver estratto la chiave con Frida
Alesx
"""

import base64
import json
import sys
from pathlib import Path

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
except ImportError:
    print("[ERROR] pycryptodome non installato")
    print("Installa con: pip install pycryptodome")
    sys.exit(1)

def decrypt_file(filepath, key_hex):
    """
    Decrittografa un file di salvataggio usando la chiave AES
    
    Args:
        filepath: Path al file JSON criptato
        key_hex: Chiave AES in formato hex (es: "0123456789ABCDEF...")
    """
    print(f"\n[*] Decrittazione di: {filepath}")
    
    # Converti chiave da hex a bytes
    try:
        key = bytes.fromhex(key_hex)
        print(f"[OK] Chiave caricata ({len(key)} bytes)")
    except ValueError:
        print("[ERROR] Chiave hex non valida")
        return None
    
    # Leggi file
    with open(filepath, 'r', encoding='utf-8') as f:
        encoded = f.read().strip()
    
    # Decodifica Base64
    try:
        encrypted_data = base64.b64decode(encoded)
        print(f"[OK] Base64 decodificato ({len(encrypted_data)} bytes)")
    except Exception as e:
        print(f"[ERROR] Decodifica Base64 fallita: {e}")
        return None
    
    # Prova AES CBC (IV = primi 16 bytes)
    if len(encrypted_data) >= 16:
        try:
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(ciphertext)
            
            # Rimuovi padding
            try:
                decrypted = unpad(decrypted, AES.block_size)
            except:
                pass
            
            # Converti in JSON
            try:
                json_data = json.loads(decrypted.decode('utf-8'))
                print("[OK] Decrittazione riuscita! (AES-CBC)")
                return json_data
            except:
                # Prova senza padding
                try:
                    json_data = json.loads(decrypted.decode('utf-8').rstrip('\x00'))
                    print("[OK] Decrittazione riuscita! (AES-CBC, no padding)")
                    return json_data
                except:
                    pass
        except Exception as e:
            print(f"[NO] AES-CBC fallito: {e}")
    
    # Prova AES ECB
    try:
        cipher = AES.new(key, AES.MODE_ECB)
        decrypted = cipher.decrypt(encrypted_data)
        
        try:
            decrypted = unpad(decrypted, AES.block_size)
        except:
            pass
        
        try:
            json_data = json.loads(decrypted.decode('utf-8'))
            print("[OK] Decrittazione riuscita! (AES-ECB)")
            return json_data
        except:
            pass
    except Exception as e:
        print(f"[NO] AES-ECB fallito: {e}")
    
    print("[ERROR] Nessun metodo di decrittazione ha funzionato")
    return None

def encrypt_file(data, key_hex):
    """
    Crittografa dati JSON usando la chiave AES
    
    Args:
        data: Dati JSON (dict/list)
        key_hex: Chiave AES in formato hex
    
    Returns:
        String Base64 criptata
    """
    # Converti chiave
    key = bytes.fromhex(key_hex)
    
    # Converti JSON in bytes
    json_str = json.dumps(data, ensure_ascii=False)
    json_bytes = json_str.encode('utf-8')
    
    # Padding PKCS7
    from Crypto.Util.Padding import pad
    padded = pad(json_bytes, AES.block_size)
    
    # Genera IV casuale
    import os
    iv = os.urandom(16)
    
    # Cripta
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(padded)
    
    # Combina IV + ciphertext e codifica in Base64
    encrypted_data = iv + ciphertext
    encoded = base64.b64encode(encrypted_data).decode('ascii')
    
    return encoded

def main():
    print("="*60)
    print("MAGIC SURVIVAL - DECRYPT/ENCRYPT WITH KEY")
    print("Alesx")
    print("="*60)
    
    # Chiedi chiave
    print("\n[1] Inserisci la chiave AES (formato hex)")
    print("    Esempio: 0123456789ABCDEF0123456789ABCDEF")
    print("    (Ottenuta con Frida da /sdcard/magic_survival_key.txt)")
    print()
    
    key_hex = input("Chiave (hex): ").strip()
    
    if not key_hex:
        print("[ERROR] Chiave vuota")
        return
    
    # Menu
    while True:
        print("\n" + "="*60)
        print("MENU")
        print("="*60)
        print("1. Decrittografa file singolo")
        print("2. Decrittografa tutti i file in files/")
        print("3. Modifica e ricrittografa file")
        print("0. Esci")
        print()
        
        choice = input("Scelta: ").strip()
        
        if choice == "0":
            print("\n[OK] Arrivederci!")
            break
        
        elif choice == "1":
            filepath = input("\nPath del file: ").strip()
            if not Path(filepath).exists():
                print("[ERROR] File non trovato")
                continue
            
            data = decrypt_file(filepath, key_hex)
            if data:
                print("\n[DATI DECRITTATI]")
                print(json.dumps(data, indent=2, ensure_ascii=False)[:500])
                
                # Salva
                save = input("\nSalvare in file JSON? (s/n): ").strip().lower()
                if save == 's':
                    output = Path(filepath).stem + "_decrypted.json"
                    with open(output, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"[OK] Salvato in: {output}")
        
        elif choice == "2":
            files_dir = Path("files")
            if not files_dir.exists():
                print("[ERROR] Cartella files/ non trovata")
                continue
            
            output_dir = Path("decrypted")
            output_dir.mkdir(exist_ok=True)
            
            count = 0
            for json_file in files_dir.glob("*.json"):
                data = decrypt_file(json_file, key_hex)
                if data:
                    output = output_dir / f"{json_file.stem}_decrypted.json"
                    with open(output, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    count += 1
            
            print(f"\n[OK] Decrittati {count} file in: {output_dir}")
        
        elif choice == "3":
            filepath = input("\nPath del file decrittato (JSON): ").strip()
            if not Path(filepath).exists():
                print("[ERROR] File non trovato")
                continue
            
            # Carica JSON
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print("\n[INFO] Modifica il file JSON manualmente, poi premi INVIO")
            input("      (usa un editor di testo per modificare il file)")
            
            # Ricarica (potrebbero esserci state modifiche)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print("[INFO] Ricrittazione in corso...")
            encrypted = encrypt_file(data, key_hex)
            
            # Salva
            output = Path(filepath).stem.replace("_decrypted", "") + ".json"
            output_path = Path("encrypted") / output
            output_path.parent.mkdir(exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(encrypted)
            
            print(f"[OK] File crittografato salvato in: {output_path}")
            print("[INFO] Ora puoi trasferirlo sul dispositivo!")
        
        else:
            print("[ERROR] Scelta non valida")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Interrotto dall'utente")
    except Exception as e:
        print(f"\n[ERROR] Errore: {e}")
        import traceback
        traceback.print_exc()


