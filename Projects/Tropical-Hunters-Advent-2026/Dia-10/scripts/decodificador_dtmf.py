
import numpy as np
from scipy.io import wavfile
from itertools import groupby

# 1. Lectura de la evidencia
frecuencia, muestras = wavfile.read("radio_polo.wav")
muestras = muestras.astype(float)

# 2. Frecuencias estandar DTMF
bajas = np.array([697, 770, 852, 941])
altas = np.array([1209, 1336, 1477, 1633])

teclado = [
    ["1", "2", "3", "A"],
    ["4", "5", "6", "B"],
    ["7", "8", "9", "C"],
    ["*", "0", "#", "D"]
]

# 3. Parametros de analisis
ventana_ms = 40
avance_ms = 10

ventana = round(frecuencia * ventana_ms / 1000)
avance = round(frecuencia * avance_ms / 1000)

nfft = 8192

frecuencias = np.fft.rfftfreq(nfft, 1 / frecuencia)
hann = np.hanning(ventana)

# 4. Medicion de energia en frecuencias DTMF
def medir(espectro, objetivo):
    zona = np.abs(frecuencias - objetivo) <= 25
    return np.max(espectro[zona])

# 5. Identificacion de simbolos
def detectar(fragmento):

    fragmento = fragmento - np.mean(fragmento)

    espectro = np.abs(
        np.fft.rfft(fragmento * hann, n=nfft)
    )

    energia_bajas = np.array([
        medir(espectro, f) for f in bajas
    ])

    energia_altas = np.array([
        medir(espectro, f) for f in altas
    ])

    fila = np.argmax(energia_bajas)
    columna = np.argmax(energia_altas)

    baja = energia_bajas[fila]
    alta = energia_altas[columna]

    segunda_baja = np.sort(energia_bajas)[-2]
    segunda_alta = np.sort(energia_altas)[-2]

    # Descartar tonos debiles
    if min(baja, alta) < 150000:
        return None

    # Comprobar que ambos tonos tengan fuerza similar
    if min(baja, alta) / max(baja, alta) < 0.35:
        return None

    # Descartar frecuencias ambiguas
    if baja < 1.8 * segunda_baja:
        return None

    if alta < 1.8 * segunda_alta:
        return None

    return teclado[fila][columna]

# 6. Recorrer la grabacion completa
detecciones = []

print("=== DECODIFICADOR DTMF ===")
print("Frecuencia:", frecuencia)
print("Duracion:", len(muestras) / frecuencia)
print("Ventana:", ventana_ms, "ms")
print("Avance:", avance_ms, "ms")
print("\nAnalizando audio...\n")

for inicio in range(
    0, len(muestras) - ventana + 1, avance
):

    fragmento = muestras[inicio:inicio + ventana]
    simbolo = detectar(fragmento)

    detecciones.append(simbolo)

# 7. Agrupar detecciones consecutivas
mensaje = []
posicion = 0

print("=== TONOS DETECTADOS ===")

for simbolo, grupo in groupby(detecciones):

    cantidad = len(list(grupo))

    tiempo = posicion * avance / frecuencia
    duracion = cantidad * avance / frecuencia

    # Exigir al menos tres detecciones consecutivas
    if simbolo is not None and cantidad >= 3:

        mensaje.append(simbolo)

        print(
            f"{tiempo:7.3f} s | "
            f"{simbolo} | "
            f"{duracion * 1000:.0f} ms"
        )

    posicion += cantidad

# 8. Reconstruccion del mensaje
resultado = "".join(mensaje)

print("\n=== SECUENCIA RECUPERADA ===")
print(resultado)

print("\nCantidad de simbolos:", len(resultado))

# 9. Decodificacion ASCII decimal

if resultado.startswith("#") and resultado.endswith("#"):

    contenido = resultado[1:-1]
    grupos = contenido.split("*")

    if all(len(g) == 3 and g.isdigit()
           and 0 <= int(g) <= 127 for g in grupos):

        texto = "".join(chr(int(g)) for g in grupos)

        print("\n=== MENSAJE DECODIFICADO ===")
        print(texto)
        print("\nCaracteres recuperados:", len(texto))

    else:
        print("Error: grupos ASCII invalidos")

else:
    print("Error: delimitadores incorrectos")