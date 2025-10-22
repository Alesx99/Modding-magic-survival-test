#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Magic Survival - Save File Decoder/Encoder
Analizzatore e modificatore dei file di salvataggio
Alesx
"""

import base64
import json
import zlib
import gzip
import os
from pathlib import Path

def analyze_file(filepath):
    """Analizza un file per capire il tipo di encoding"""
    print(f"\n{'='*60}")
    print(f"Analizzando: {filepath}")
    print(f"{'='*60}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read().strip()
    
    print(f"Lunghezza contenuto: {len(content)} caratteri")
    print(f"Prime 100 caratteri: {content[:100]}")
    
    # Verifica se è JSON valido direttamente
    try:
        data = json.loads(content)
        print("[OK] File JSON valido (non criptato)")
        print(f"Contenuto: {data}")
        return data, "plain_json"
    except:
        print("[NO] Non e' JSON valido diretto")
    
    # Tenta decodifica Base64
    try:
        decoded = base64.b64decode(content)
        print(f"[OK] Decodifica Base64 riuscita ({len(decoded)} bytes)")
        print(f"Primi 50 bytes (hex): {decoded[:50].hex()}")
        print(f"Primi 50 bytes (raw): {decoded[:50]}")
        
        # Tenta di interpretare come JSON
        try:
            json_data = json.loads(decoded.decode('utf-8'))
            print("[OK] Decodificato come JSON!")
            return json_data, "base64_json"
        except:
            print("[NO] Non e' JSON dopo Base64")
        
        # Tenta decompressione zlib
        try:
            decompressed = zlib.decompress(decoded)
            print(f"[OK] Decompressi con zlib ({len(decompressed)} bytes)")
            print(f"Contenuto: {decompressed[:200]}")
            try:
                json_data = json.loads(decompressed.decode('utf-8'))
                print("[OK] JSON dopo Base64+zlib!")
                return json_data, "base64_zlib_json"
            except:
                print("[NO] Non e' JSON dopo zlib")
                return decompressed, "base64_zlib"
        except:
            print("[NO] Non e' compresso con zlib")
        
        # Tenta decompressione gzip
        try:
            decompressed = gzip.decompress(decoded)
            print(f"[OK] Decompressi con gzip ({len(decompressed)} bytes)")
            print(f"Contenuto: {decompressed[:200]}")
            try:
                json_data = json.loads(decompressed.decode('utf-8'))
                print("[OK] JSON dopo Base64+gzip!")
                return json_data, "base64_gzip_json"
            except:
                return decompressed, "base64_gzip"
        except:
            print("[NO] Non e' compresso con gzip")
        
        # Tenta XOR con chiavi comuni
        for key in [0x42, 0x69, 0x13, 0xFF, 0xAA, 0x55]:
            xored = bytes([b ^ key for b in decoded])
            try:
                json_data = json.loads(xored.decode('utf-8'))
                print(f"[OK] XOR con chiave {hex(key)} ha prodotto JSON valido!")
                return json_data, f"base64_xor_{hex(key)}_json"
            except:
                pass
        
        return decoded, "base64_unknown"
        
    except Exception as e:
        print(f"[NO] Decodifica Base64 fallita: {e}")
    
    return None, "unknown"

def decode_file(filepath):
    """Decodifica un file di salvataggio"""
    data, method = analyze_file(filepath)
    return data, method

def encode_file(data, method):
    """Ricodifica i dati nel formato originale"""
    if method == "plain_json":
        return json.dumps(data, ensure_ascii=False)
    
    elif method == "base64_json":
        json_str = json.dumps(data, ensure_ascii=False)
        encoded = base64.b64encode(json_str.encode('utf-8'))
        return encoded.decode('ascii')
    
    elif method == "base64_zlib_json":
        json_str = json.dumps(data, ensure_ascii=False)
        compressed = zlib.compress(json_str.encode('utf-8'))
        encoded = base64.b64encode(compressed)
        return encoded.decode('ascii')
    
    elif method == "base64_gzip_json":
        json_str = json.dumps(data, ensure_ascii=False)
        compressed = gzip.compress(json_str.encode('utf-8'))
        encoded = base64.b64encode(compressed)
        return encoded.decode('ascii')
    
    elif method.startswith("base64_xor_"):
        # Estrai la chiave XOR
        key = int(method.split('_')[2], 16)
        json_str = json.dumps(data, ensure_ascii=False)
        xored = bytes([b ^ key for b in json_str.encode('utf-8')])
        encoded = base64.b64encode(xored)
        return encoded.decode('ascii')
    
    else:
        raise ValueError(f"Metodo di encoding non supportato: {method}")

def main():
    """Analizza tutti i file JSON nella cartella files/"""
    files_dir = Path("files")
    
    print("\n" + "="*60)
    print("MAGIC SURVIVAL - SAVE FILE ANALYZER")
    print("Alesx")
    print("="*60)
    
    results = {}
    
    # Analizza tutti i file JSON
    for json_file in files_dir.glob("*.json"):
        try:
            data, method = decode_file(json_file)
            results[json_file.name] = {
                'method': method,
                'data': data,
                'success': data is not None
            }
        except Exception as e:
            print(f"\n[ERROR] Errore con {json_file.name}: {e}")
            results[json_file.name] = {
                'method': 'error',
                'data': None,
                'success': False,
                'error': str(e)
            }
    
    # Riepilogo
    print("\n" + "="*60)
    print("RIEPILOGO ANALISI")
    print("="*60)
    
    for filename, result in results.items():
        status = "[OK]" if result['success'] else "[NO]"
        print(f"{status} {filename:45s} -> {result['method']}")
    
    # Salva il riepilogo
    with open("analysis_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n[OK] Report completo salvato in: analysis_report.json")

if __name__ == "__main__":
    main()

