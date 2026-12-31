#!/usr/bin/env python3
"""Helper para abrir epilogo.enc. No contiene secretos.

El archivo esta cifrado con AES-GCM. La llave se deriva con scrypt a partir de
la frase meta de 24 palabras (la que se arma juntando las 24 piezas del
adviento), normalizada: minusculas, sin tildes y con un solo espacio entre
palabras. La sal esta en los primeros 16 bytes del archivo.

Uso:
    python3 descifrar.py "<frase de 24 palabras>"
    python3 descifrar.py            # la pide por teclado

Requiere: cryptography  (pip install cryptography). scrypt es de la stdlib.
"""
import hashlib
import sys
import unicodedata
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ENC = Path(__file__).resolve().parent / "epilogo.enc"


def normalizar(frase: str) -> bytes:
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFKD", frase) if not unicodedata.combining(c)
    )
    sin_signos = "".join(
        c if (c.isalnum() or c.isspace()) else " " for c in sin_tildes.lower()
    )
    return " ".join(sin_signos.split()).encode("utf-8")


def main() -> None:
    frase = sys.argv[1] if len(sys.argv) > 1 else input("Frase de 24 palabras: ")
    blob = ENC.read_bytes()
    salt, nonce, ct = blob[:16], blob[16:28], blob[28:]
    key = hashlib.scrypt(normalizar(frase), salt=salt, n=2**14, r=8, p=1, dklen=32)
    try:
        texto = AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")
    except Exception:
        print("Frase incorrecta: no se pudo abrir el sobre.")
        sys.exit(1)
    print(texto)


if __name__ == "__main__":
    main()
