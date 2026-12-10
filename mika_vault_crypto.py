import os
import sys
import base64
import hashlib
import secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def derive_key(passphrase: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, 200_000, dklen=32)

def encrypt_file(filepath: str, passphrase: str, split_mode: bool = False):
    with open(filepath, "rb") as f:
        plaintext = f.read()

    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(12)
    key = derive_key(passphrase, salt)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)

    out_path = filepath + ".mika"
    with open(out_path, "wb") as f:
        f.write(b"MIKA_V1\x00" + salt + nonce + ciphertext)

    print(f"[OK] Datei verschluesselt -> {out_path}")
    if split_mode:
        half = len(passphrase) // 2
        print(f"  -> Schluessel-Teil A (Knoten 1): {passphrase[:half]}")
        print(f"  -> Schluessel-Teil B (Knoten 2): {passphrase[half:]}")

def decrypt_file(filepath: str, passphrase: str):
    with open(filepath, "rb") as f:
        raw = f.read()

    if not raw.startswith(b"MIKA_V1\x00"):
        raise ValueError("Ungueltiges Dateiformat (kein MIKA_V1-Header).")

    salt, nonce, ciphertext = raw[8:24], raw[24:36], raw[36:]
    key = derive_key(passphrase, salt)
    plaintext = AESGCM(key).decrypt(nonce, ciphertext, None)

    out_path = filepath[:-5] if filepath.endswith(".mika") else filepath + ".dec"
    with open(out_path, "wb") as f:
        f.write(plaintext)

    print(f"[OK] Datei entschluesselt -> {out_path}")

if __name__ == "__main__":
    print("=== MIKA VAULT CRYPTO (AES-256-GCM & SPLIT-KEY) ===")
    if len(sys.argv) < 4:
        print("Verwendung:")
        print("  Verschluesseln : python3 mika_vault_crypto.py enc <datei> <passwort> [--split]")
        print("  Entschluesseln : python3 mika_vault_crypto.py dec <datei.mika> <passwort>")
        sys.exit(0)

    mode, target, pw = sys.argv[1].lower(), sys.argv[2], sys.argv[3]
    if mode == "enc":
        encrypt_file(target, pw, split_mode=("--split" in sys.argv))
    elif mode == "dec":
        decrypt_file(target, pw)
