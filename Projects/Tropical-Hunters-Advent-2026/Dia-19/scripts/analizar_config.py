import tarfile
import base64

with tarfile.open("servidor_reparto.tar.gz", "r:gz") as tar:
    datos = tar.extractfile(
        "servidor_reparto/usr/local/sbin/rutas-sync.sh"
    ).read()

lineas = datos.splitlines()
inicio = next(i for i, l in enumerate(lineas) if l.startswith(b"cat <<"))
fin = lineas.index(b"B64", inicio + 1)

payload = b"".join(lineas[inicio + 1:fin])
decodificado = base64.b64decode(payload, validate=True)

print("Base64: OK")
print("Bytes decodificados:", len(decodificado))
print("Cabecera:", decodificado[:16].hex(" ").upper())

import gzip
import hashlib

config = gzip.decompress(decodificado)

with open("beacon_recuperado.conf", "xb") as f:
    f.write(config)

print("\nBytes recuperados:", len(config))
print("SHA256:", hashlib.sha256(config).hexdigest())

print("\n=== CONFIGURACION RECUPERADA ===")
print(config.decode("utf-8"))