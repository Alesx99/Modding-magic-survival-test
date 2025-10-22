#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - IL2CPP Metadata Analyzer
Estrae stringhe e possibili chiavi dal metadata
Alesx
"""

import os
import re
from pathlib import Path

def extract_strings_from_binary(filepath, min_length=8, max_length=128):
    """Estrae stringhe leggibili da un file binario"""
    print(f"[INFO] Estrazione stringhe da {filepath}...")
    
    with open(filepath, 'rb') as f:
        data = f.read()
    
    # Pattern per stringhe ASCII stampabili
    ascii_pattern = rb'[\x20-\x7E]{' + str(min_length).encode() + rb',}'  
    
    # Cerca stringhe ASCII
    strings = []
    for match in re.finditer(rb'[\x20-\x7E]{8,128}', data):
        s = match.group().decode('ascii', errors='ignore')
        if s and len(s) >= min_length:
            strings.append(s)
    
    # Cerca stringhe Unicode (UTF-16)
    for match in re.finditer(rb'(?:[\x20-\x7E]\x00){8,64}', data):
        try:
            s = match.group().decode('utf-16-le', errors='ignore')
            if s and len(s) >= min_length:
                strings.append(s)
        except:
            pass
    
    return strings

def find_crypto_keywords(strings):
    """Cerca keyword crypto nelle stringhe"""
    keywords = [
        'encrypt', 'decrypt', 'cipher', 'key', 'aes', 'des', 'rsa',
        'crypto', 'hash', 'md5', 'sha', 'password', 'secret',
        'save', 'load', 'file', 'data', 'json', 'playerprefs',
        'secure', 'obfuscate'
    ]
    
    matches = []
    for s in strings:
        s_lower = s.lower()
        for kw in keywords:
            if kw in s_lower:
                matches.append(s)
                break
    
    return matches

def find_potential_keys(data, key_length=16):
    """Cerca possibili chiavi AES (16 bytes) nel file"""
    print(f"[INFO] Ricerca chiavi di lunghezza {key_length} bytes...")
    
    # Cerca sequenze di bytes che potrebbero essere chiavi
    keys = []
    
    # Cerca stringhe di esattamente 16 caratteri ASCII
    for match in re.finditer(rb'[\x20-\x7E]{16}', data):
        key = match.group()
        keys.append(key)
    
    # Cerca anche pattern hex comuni
    for match in re.finditer(rb'[0-9A-Fa-f]{32}', data):
        try:
            hex_str = match.group().decode('ascii')
            key = bytes.fromhex(hex_str)
            if len(key) == 16:
                keys.append(key)
        except:
            pass
    
    return list(set(keys))  # Rimuovi duplicati

def main():
    """Analizza metadata IL2CPP"""
    print("="*60)
    print("MAGIC SURVIVAL - IL2CPP METADATA ANALYZER")
    print("Alesx")
    print("="*60)
    
    metadata_file = Path("files/il2cpp/Metadata/global-metadata.dat")
    
    if not metadata_file.exists():
        print(f"[ERROR] File non trovato: {metadata_file}")
        return
    
    # Leggi file
    with open(metadata_file, 'rb') as f:
        data = f.read()
    
    print(f"[INFO] Dimensione file: {len(data)} bytes")
    
    # Estrai stringhe
    print("\n[1] Estrazione stringhe...")
    strings = extract_strings_from_binary(metadata_file)
    print(f"[OK] Trovate {len(strings)} stringhe")
    
    # Cerca keyword crypto
    print("\n[2] Ricerca keyword crypto...")
    crypto_strings = find_crypto_keywords(strings)
    print(f"[OK] Trovate {len(crypto_strings)} stringhe rilevanti")
    
    # Mostra le prime 50
    print("\n--- Stringhe rilevanti per crypto/save ---")
    for s in crypto_strings[:50]:
        print(f"  - {s}")
    
    # Cerca possibili chiavi
    print("\n[3] Ricerca possibili chiavi AES...")
    keys = find_potential_keys(data)
    print(f"[OK] Trovate {len(keys)} possibili chiavi")
    
    # Salva risultati
    output = {
        'total_strings': len(strings),
        'crypto_strings': crypto_strings[:200],  # Limita output
        'potential_keys': [k.hex() for k in keys[:100]],
        'potential_keys_ascii': [k.decode('ascii', errors='ignore') for k in keys[:100]]
    }
    
    with open("il2cpp_analysis.txt", "w", encoding="utf-8") as f:
        f.write("="*60 + "\n")
        f.write("IL2CPP METADATA ANALYSIS\n")
        f.write("="*60 + "\n\n")
        
        f.write("CRYPTO/SAVE RELATED STRINGS:\n")
        f.write("-"*60 + "\n")
        for s in crypto_strings:
            f.write(f"{s}\n")
        
        f.write("\n" + "="*60 + "\n")
        f.write("POTENTIAL AES KEYS (16 bytes):\n")
        f.write("-"*60 + "\n")
        for i, key in enumerate(keys[:50]):
            f.write(f"\nKey #{i+1}:\n")
            f.write(f"  HEX: {key.hex()}\n")
            f.write(f"  ASCII: {key.decode('ascii', errors='ignore')}\n")
        
        f.write("\n" + "="*60 + "\n")
        f.write("ALL STRINGS (first 500):\n")
        f.write("-"*60 + "\n")
        for s in strings[:500]:
            f.write(f"{s}\n")
    
    print(f"\n[OK] Risultati salvati in: il2cpp_analysis.txt")
    
    # Prova chiavi trovate su un file di test
    print("\n[4] Test chiavi trovate...")
    test_chiavi_su_file(keys)

def test_chiavi_su_file(keys):
    """Testa le chiavi trovate su un file di save"""
    import base64
    try:
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import unpad
    except:
        print("[INFO] pycryptodome necessario per test")
        return
    
    test_file = "files/List_GlobalValue.json"
    
    if not Path(test_file).exists():
        return
    
    with open(test_file, 'r') as f:
        encoded = f.read().strip()
    
    data = base64.b64decode(encoded)
    
    print(f"[INFO] Testing {len(keys)} chiavi su {test_file}...")
    
    for i, key in enumerate(keys):
        # AES CBC
        try:
            if len(data) >= 16:
                iv = data[:16]
                ciphertext = data[16:]
                cipher = AES.new(key, AES.MODE_CBC, iv)
                decrypted = cipher.decrypt(ciphertext)
                
                try:
                    decrypted = unpad(decrypted, AES.block_size)
                except:
                    pass
                
                try:
                    import json
                    result = json.loads(decrypted.decode('utf-8'))
                    print(f"\n[SUCCESS!] Chiave #{i+1} funziona!")
                    print(f"Chiave (hex): {key.hex()}")
                    print(f"Chiave (ascii): {key.decode('ascii', errors='ignore')}")
                    print(f"Dati: {json.dumps(result, indent=2)[:200]}")
                    return key
                except:
                    pass
        except:
            pass
        
        # AES ECB
        try:
            cipher = AES.new(key, AES.MODE_ECB)
            decrypted = cipher.decrypt(data)
            try:
                decrypted = unpad(decrypted, AES.block_size)
            except:
                pass
            
            try:
                import json
                result = json.loads(decrypted.decode('utf-8'))
                print(f"\n[SUCCESS!] Chiave #{i+1} funziona (ECB)!")
                print(f"Chiave (hex): {key.hex()}")
                print(f"Chiave (ascii): {key.decode('ascii', errors='ignore')}")
                print(f"Dati: {json.dumps(result, indent=2)[:200]}")
                return key
            except:
                pass
        except:
            pass
    
    print("[INFO] Nessuna chiave funzionante tra quelle trovate")
    return None

if __name__ == "__main__":
    main()


