#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Advanced Save File Decoder
Decoder avanzato con supporto AES e altri algoritmi
Alesx
"""

import base64
import json
import os
import hashlib
from pathlib import Path

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    CRYPTO_AVAILABLE = True
except ImportError:
    print("[INFO] pycryptodome non installato. Installo...")
    os.system("pip install pycryptodome")
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    CRYPTO_AVAILABLE = True

def try_aes_decrypt(data, key, iv=None):
    """Prova a decifrare con AES"""
    try:
        # AES-128 CBC
        if iv is None:
            # Usa i primi 16 bytes come IV
            iv = data[:16]
            ciphertext = data[16:]
        else:
            ciphertext = data
        
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted = cipher.decrypt(ciphertext)
        
        # Rimuovi padding
        try:
            decrypted = unpad(decrypted, AES.block_size)
        except:
            pass
        
        # Verifica se è JSON valido
        try:
            result = json.loads(decrypted.decode('utf-8'))
            return result, "aes_cbc_json"
        except:
            # Prova senza unpad
            try:
                result = json.loads(decrypted.decode('utf-8').rstrip('\x00'))
                return result, "aes_cbc_json_nopad"
            except:
                pass
        
        return None, None
    except Exception as e:
        return None, None

def try_aes_ecb_decrypt(data, key):
    """Prova AES ECB mode"""
    try:
        cipher = AES.new(key, AES.MODE_ECB)
        decrypted = cipher.decrypt(data)
        
        try:
            decrypted = unpad(decrypted, AES.block_size)
        except:
            pass
        
        try:
            result = json.loads(decrypted.decode('utf-8'))
            return result, "aes_ecb_json"
        except:
            try:
                result = json.loads(decrypted.decode('utf-8').rstrip('\x00'))
                return result, "aes_ecb_json_nopad"
            except:
                pass
        
        return None, None
    except:
        return None, None

def generate_keys(package_name="com.vkslrzm.Zombie"):
    """Genera possibili chiavi da package name e altre stringhe"""
    keys = []
    
    # Chiavi derivate dal package name
    keys.append(hashlib.md5(package_name.encode()).digest())
    keys.append(hashlib.sha256(package_name.encode()).digest()[:16])
    keys.append(hashlib.sha1(package_name.encode()).digest()[:16])
    
    # Chiavi comuni per giochi Unity
    common_strings = [
        "MagicSurvival",
        "MAGICSURVIVAL",
        "magicsurvival",
        "Zombie",
        "SaveGame",
        "SAVEGAME",
        "savegame",
        "com.vkslrzm",
        "vkslrzm",
        "UnityEngine",
        "12345678901234567890",
        "1234567890123456",
    ]
    
    for s in common_strings:
        keys.append(hashlib.md5(s.encode()).digest())
        keys.append(hashlib.sha256(s.encode()).digest()[:16])
        keys.append(s.encode().ljust(16, b'\x00')[:16])
    
    # Chiave di SystemInfo (usata spesso da Unity)
    keys.append(b'0123456789ABCDEF')
    keys.append(b'ABCDEFGHIJKLMNOP')
    keys.append(b'\x00' * 16)
    keys.append(b'\xFF' * 16)
    
    return keys

def analyze_file_advanced(filepath):
    """Analisi avanzata con AES"""
    print(f"\n{'='*60}")
    print(f"Analizzando: {filepath}")
    print(f"{'='*60}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read().strip()
    
    # Controlla se è JSON plain
    try:
        data = json.loads(content)
        print("[OK] JSON non criptato")
        return data, "plain_json"
    except:
        pass
    
    # Decodifica Base64
    try:
        decoded = base64.b64decode(content)
        print(f"[OK] Base64 decoded: {len(decoded)} bytes")
    except:
        print("[NO] Non e' Base64 valido")
        return None, "unknown"
    
    # Genera chiavi
    keys = generate_keys()
    
    print(f"[INFO] Provo {len(keys)} chiavi diverse...")
    
    # Prova AES CBC
    for i, key in enumerate(keys):
        result, method = try_aes_decrypt(decoded, key)
        if result is not None:
            print(f"[SUCCESS] Trovata chiave valida #{i}!")
            print(f"Chiave (hex): {key.hex()}")
            print(f"Metodo: {method}")
            print(f"Dati decrittati: {json.dumps(result, indent=2)[:500]}")
            return result, method, key
    
    # Prova AES ECB
    for i, key in enumerate(keys):
        result, method = try_aes_ecb_decrypt(decoded, key)
        if result is not None:
            print(f"[SUCCESS] Trovata chiave valida #{i} (ECB)!")
            print(f"Chiave (hex): {key.hex()}")
            print(f"Metodo: {method}")
            print(f"Dati decrittati: {json.dumps(result, indent=2)[:500]}")
            return result, method, key
    
    # Prova con IV custom (primi 16 bytes di dati come chiave)
    if len(decoded) >= 32:
        test_key = decoded[:16]
        result, method = try_aes_decrypt(decoded[16:], test_key, decoded[16:32])
        if result is not None:
            print(f"[SUCCESS] Chiave derivata dai dati stessi!")
            print(f"Chiave (hex): {test_key.hex()}")
            return result, method, test_key
    
    print("[NO] Nessuna chiave funzionante trovata")
    return None, "encrypted_unknown", None

def main():
    """Analizza file con metodo avanzato"""
    print("="*60)
    print("MAGIC SURVIVAL - ADVANCED SAVE FILE DECODER")
    print("Alesx")
    print("="*60)
    
    # Analizza un file di test
    test_files = [
        "files/List_FirstValue.json",  # Plain JSON (controllo)
        "files/Array_Int_AutoSaveGame.json",  # File criptato grande
        "files/List_GlobalValue.json",  # File medio
        "files/List_Book_CoreAbility.json",  # File piccolo
    ]
    
    results = {}
    
    for filepath in test_files:
        if not Path(filepath).exists():
            continue
        
        result = analyze_file_advanced(filepath)
        if len(result) == 3:
            data, method, key = result
            results[filepath] = {
                'success': data is not None,
                'method': method,
                'key': key.hex() if key else None,
                'data': data
            }
        else:
            data, method = result
            results[filepath] = {
                'success': data is not None,
                'method': method,
                'key': None,
                'data': data
            }
    
    # Salva risultati
    with open("advanced_analysis.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n[OK] Analisi completata. Risultati in: advanced_analysis.json")
    
    # Mostra riepilogo
    print("\n" + "="*60)
    print("RIEPILOGO")
    print("="*60)
    for filepath, info in results.items():
        status = "[SUCCESS]" if info['success'] and info['method'] not in ['plain_json'] else "[CRYPTO]" if info['success'] else "[FAILED]"
        print(f"{status} {Path(filepath).name}")
        if info['key']:
            print(f"         Chiave: {info['key']}")

if __name__ == "__main__":
    main()


