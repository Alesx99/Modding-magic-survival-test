/**
 * Magic Survival - Frida Hook Script
 * Intercetta e logga operazioni di save/load
 * Alesx
 */

console.log("");
console.log("="*60);
console.log("Magic Survival - Frida Hook Script");
console.log("Alesx");
console.log("="*60);

Java.perform(function() {
    console.log("[*] Inizializzazione hook...");
    
    // ============================================
    // ENUMERAZIONE CLASSI
    // ============================================
    
    console.log("\n[1] Ricerca classi di salvataggio...");
    
    var saveClasses = [];
    try {
        Java.enumerateLoadedClasses({
            onMatch: function(className) {
                var lowerClass = className.toLowerCase();
                if (lowerClass.indexOf("save") !== -1 || 
                    lowerClass.indexOf("file") !== -1 ||
                    lowerClass.indexOf("prefs") !== -1 ||
                    lowerClass.indexOf("data") !== -1 ||
                    lowerClass.indexOf("json") !== -1) {
                    saveClasses.push(className);
                }
            },
            onComplete: function() {}
        });
    } catch(e) {
        console.log("[!] Errore enumerazione: " + e);
    }
    
    console.log("[*] Trovate " + saveClasses.length + " classi potenziali");
    saveClasses.slice(0, 20).forEach(function(cls) {
        console.log("    - " + cls);
    });
    
    // ============================================
    // HOOK FILE I/O
    // ============================================
    
    console.log("\n[2] Hook su File I/O...");
    
    // FileOutputStream
    try {
        var FileOutputStream = Java.use("java.io.FileOutputStream");
        FileOutputStream.write.overload('[B').implementation = function(bytes) {
            var path = this.toString();
            if (path.indexOf("Zombie") !== -1 || path.indexOf(".json") !== -1) {
                console.log("\n[FileOutputStream.write]");
                console.log("  Path: " + path);
                console.log("  Bytes: " + bytes.length);
                
                // Prova a convertire in stringa
                try {
                    var str = "";
                    for (var i = 0; i < Math.min(bytes.length, 200); i++) {
                        var byte = bytes[i] & 0xFF;
                        if (byte >= 32 && byte <= 126) {
                            str += String.fromCharCode(byte);
                        } else {
                            str += ".";
                        }
                    }
                    console.log("  Preview: " + str);
                } catch(e) {}
                
                // Logga hex
                var hex = "";
                for (var i = 0; i < Math.min(bytes.length, 32); i++) {
                    var b = bytes[i] & 0xFF;
                    hex += ("0" + b.toString(16)).slice(-2);
                }
                console.log("  Hex: " + hex);
            }
            return this.write(bytes);
        };
        console.log("[OK] FileOutputStream hooked");
    } catch(e) {
        console.log("[!] FileOutputStream hook failed: " + e);
    }
    
    // FileInputStream
    try {
        var FileInputStream = Java.use("java.io.FileInputStream");
        var read = FileInputStream.read.overload('[B');
        read.implementation = function(bytes) {
            var result = this.read(bytes);
            var path = this.toString();
            if (path.indexOf("Zombie") !== -1 || path.indexOf(".json") !== -1) {
                console.log("\n[FileInputStream.read]");
                console.log("  Path: " + path);
                console.log("  Bytes read: " + result);
            }
            return result;
        };
        console.log("[OK] FileInputStream hooked");
    } catch(e) {
        console.log("[!] FileInputStream hook failed: " + e);
    }
    
    // ============================================
    // HOOK BASE64
    // ============================================
    
    console.log("\n[3] Hook su Base64...");
    
    try {
        var Base64 = Java.use("android.util.Base64");
        
        // Base64.encode
        Base64.encodeToString.overload('[B', 'int').implementation = function(data, flags) {
            var result = this.encodeToString(data, flags);
            if (data.length > 16) {  // Filtra encode piccoli
                console.log("\n[Base64.encode]");
                console.log("  Input length: " + data.length);
                console.log("  Output length: " + result.length);
                console.log("  First 64 chars: " + result.substring(0, 64));
                
                // Logga hex input
                var hex = "";
                for (var i = 0; i < Math.min(data.length, 32); i++) {
                    var b = data[i] & 0xFF;
                    hex += ("0" + b.toString(16)).slice(-2);
                }
                console.log("  Input hex: " + hex);
            }
            return result;
        };
        
        // Base64.decode
        Base64.decode.overload('java.lang.String', 'int').implementation = function(str, flags) {
            var result = this.decode(str, flags);
            if (str.length > 32) {  // Filtra decode piccoli
                console.log("\n[Base64.decode]");
                console.log("  Input length: " + str.length);
                console.log("  Output length: " + result.length);
                console.log("  First 64 chars: " + str.substring(0, 64));
                
                // Logga hex output
                var hex = "";
                for (var i = 0; i < Math.min(result.length, 32); i++) {
                    var b = result[i] & 0xFF;
                    hex += ("0" + b.toString(16)).slice(-2);
                }
                console.log("  Output hex: " + hex);
            }
            return result;
        };
        
        console.log("[OK] Base64 hooked");
    } catch(e) {
        console.log("[!] Base64 hook failed: " + e);
    }
    
    // ============================================
    // HOOK AES/CRYPTO
    // ============================================
    
    console.log("\n[4] Hook su Crypto...");
    
    try {
        var Cipher = Java.use("javax.crypto.Cipher");
        
        // Cipher.getInstance
        var getInstance = Cipher.getInstance.overload('java.lang.String');
        getInstance.implementation = function(transformation) {
            console.log("\n[Cipher.getInstance]");
            console.log("  Transformation: " + transformation);
            return this.getInstance(transformation);
        };
        
        // Cipher.init (qui si passa la chiave!)
        var init2 = Cipher.init.overload('int', 'java.security.Key');
        init2.implementation = function(opmode, key) {
            console.log("\n[Cipher.init] *** CHIAVE TROVATA! ***");
            console.log("  Mode: " + (opmode === 1 ? "ENCRYPT" : "DECRYPT"));
            console.log("  Key algorithm: " + key.getAlgorithm());
            console.log("  Key format: " + key.getFormat());
            
            try {
                var keyBytes = key.getEncoded();
                var keyHex = "";
                for (var i = 0; i < keyBytes.length; i++) {
                    var b = keyBytes[i] & 0xFF;
                    keyHex += ("0" + b.toString(16)).slice(-2);
                }
                console.log("  KEY (HEX): " + keyHex);
                console.log("  KEY (length): " + keyBytes.length + " bytes");
                
                // Salva la chiave in un file
                var File = Java.use("java.io.File");
                var FileOutputStream = Java.use("java.io.FileOutputStream");
                var keyFile = File.$new("/sdcard/magic_survival_key.txt");
                var fos = FileOutputStream.$new(keyFile);
                var keyStr = "Key (hex): " + keyHex + "\n";
                fos.write(Java.array('byte', keyStr.split('').map(function(c) { 
                    return c.charCodeAt(0); 
                })));
                fos.close();
                console.log("  [OK] Chiave salvata in /sdcard/magic_survival_key.txt");
            } catch(e) {
                console.log("  [!] Errore estrazione chiave: " + e);
            }
            
            return this.init(opmode, key);
        };
        
        // Cipher.init con IV
        var init4 = Cipher.init.overload('int', 'java.security.Key', 'java.security.spec.AlgorithmParameterSpec');
        init4.implementation = function(opmode, key, params) {
            console.log("\n[Cipher.init con IV] *** CHIAVE E IV TROVATI! ***");
            console.log("  Mode: " + (opmode === 1 ? "ENCRYPT" : "DECRYPT"));
            
            try {
                var keyBytes = key.getEncoded();
                var keyHex = "";
                for (var i = 0; i < keyBytes.length; i++) {
                    keyHex += ("0" + (keyBytes[i] & 0xFF).toString(16)).slice(-2);
                }
                console.log("  KEY (HEX): " + keyHex);
                
                // Estrai IV se è IvParameterSpec
                try {
                    var IvParameterSpec = Java.use("javax.crypto.spec.IvParameterSpec");
                    if (params.$className === "javax.crypto.spec.IvParameterSpec") {
                        var ivBytes = params.getIV();
                        var ivHex = "";
                        for (var i = 0; i < ivBytes.length; i++) {
                            ivHex += ("0" + (ivBytes[i] & 0xFF).toString(16)).slice(-2);
                        }
                        console.log("  IV (HEX): " + ivHex);
                    }
                } catch(e) {}
            } catch(e) {
                console.log("  [!] Errore: " + e);
            }
            
            return this.init(opmode, key, params);
        };
        
        console.log("[OK] Cipher hooked");
    } catch(e) {
        console.log("[!] Cipher hook failed: " + e);
    }
    
    // ============================================
    // HOOK PLAYERPREFS (Unity potrebbe usare questo)
    // ============================================
    
    console.log("\n[5] Hook su SharedPreferences (PlayerPrefs)...");
    
    try {
        var SharedPreferences = Java.use("android.content.SharedPreferences");
        var Editor = Java.use("android.content.SharedPreferences$Editor");
        
        // putString
        var putString = Editor.putString.overload('java.lang.String', 'java.lang.String');
        putString.implementation = function(key, value) {
            if (value.length > 100) {
                console.log("\n[SharedPreferences.putString]");
                console.log("  Key: " + key);
                console.log("  Value (first 200): " + value.substring(0, 200));
            }
            return this.putString(key, value);
        };
        
        console.log("[OK] SharedPreferences hooked");
    } catch(e) {
        console.log("[!] SharedPreferences hook failed: " + e);
    }
    
    // ============================================
    // FINE INIZIALIZZAZIONE
    // ============================================
    
    console.log("\n" + "="*60);
    console.log("[*] Tutti gli hook sono attivi!");
    console.log("[*] Gioca normalmente e salva il gioco...");
    console.log("[*] Le informazioni verranno loggare qui");
    console.log("="*60 + "\n");
});


