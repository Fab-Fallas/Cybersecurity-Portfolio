
import csv
import base64
import hashlib
import re
from pathlib import Path

carpeta = Path(__file__).resolve().parent
entrada = carpeta / "dns_sospechoso.csv"
salida = carpeta / "evidencia_recuperada.bin"

fragmentos = {}
duplicados = 0
consultas = 0

# 1. Extraer los fragmentos del CSV
with entrada.open(encoding="utf-8-sig") as archivo:
    lector = csv.DictReader(archivo)

    for fila in lector:
        dominio = fila["Info"].split()[-1]

        coincidencia = re.fullmatch(
            r"(\d{3})-([a-z2-7]+)\.x\.traviesos-c2\.lat",
            dominio,
            re.IGNORECASE
        )

        if not coincidencia:
            continue

        consultas += 1
        identificador = int(coincidencia.group(1))
        fragmento = coincidencia.group(2).upper()

        # 2. Detectar duplicados y posibles conflictos
        if identificador in fragmentos:
            if fragmentos[identificador] != fragmento:
                raise ValueError(
                    f"Conflicto en fragmento {identificador}"
                )
            duplicados += 1
        else:
            fragmentos[identificador] = fragmento

# 3. Verificar la continuidad de la secuencia
if not fragmentos:
    raise ValueError("No se encontraron fragmentos")

esperados = set(range(max(fragmentos) + 1))
faltantes = sorted(esperados - set(fragmentos))

if faltantes:
    raise ValueError(f"Fragmentos faltantes: {faltantes}")

# 4. Ordenar y concatenar
cadena = "".join(
    fragmentos[i] for i in sorted(fragmentos)
)

# 5. Añadir padding y decodificar Base32
cadena += "=" * (-len(cadena) % 8)
datos = base64.b32decode(cadena)

# 6. Guardar la evidencia sin sobrescribir archivos
with salida.open("xb") as archivo:
    archivo.write(datos)

# 7. Generar resumen forense
print("\n=== ANALISIS FORENSE DNS ===")
print(f"Consultas analizadas: {consultas}")
print(f"Fragmentos unicos: {len(fragmentos)}")
print(f"Duplicados: {duplicados}")
print(f"Fragmentos faltantes: {len(faltantes)}")
print(f"Bytes recuperados: {len(datos)}")
print(f"SHA256: {hashlib.sha256(datos).hexdigest()}")
print(f"Cabecera recuperada: {datos[:16]}")
print(f"Evidencia guardada: {salida}")
