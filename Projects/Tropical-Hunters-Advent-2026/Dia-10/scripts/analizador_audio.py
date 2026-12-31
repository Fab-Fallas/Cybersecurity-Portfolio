
import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

# 1. Lectura de la evidencia
frecuencia, muestras = wavfile.read("radio_polo.wav")

print("=== INFORMACION DEL AUDIO ===")
print("Frecuencia de muestreo:", frecuencia)
print("Cantidad de muestras:", len(muestras))
print("Tipo de datos:", muestras.dtype)
print("Dimensiones:", muestras.shape)
print("Duracion:", len(muestras) / frecuencia)
print("Primeras 10 muestras:", muestras[:10])

# 2. Forma de onda completa
tiempo = np.arange(len(muestras)) / frecuencia

plt.figure(figsize=(12, 4))
plt.plot(tiempo, muestras)
plt.xlabel("Tiempo (segundos)")
plt.ylabel("Amplitud")
plt.title("Forma de onda - radio_polo.wav")
plt.grid()
plt.tight_layout()

# 3. Seleccion de un fragmento
inicio = 3.1
fin = 3.2

indice_inicio = round(inicio * frecuencia)
indice_fin = round(fin * frecuencia)

fragmento = muestras[indice_inicio:indice_fin]

print("\n=== ANALISIS DEL FRAGMENTO ===")
print("Tiempo inicial:", inicio)
print("Tiempo final:", fin)
print("Indice inicial:", indice_inicio)
print("Indice final:", indice_fin)
print("Muestras del fragmento:", len(fragmento))

# 4. Visualizacion del fragmento
plt.figure(figsize=(12, 4))
plt.plot(tiempo[indice_inicio:indice_fin], fragmento)
plt.xlabel("Tiempo (segundos)")
plt.ylabel("Amplitud")
plt.title("Fragmento de audio")
plt.grid()
plt.tight_layout()

# 5. Transformada rapida de Fourier
ventana = np.hanning(len(fragmento))
senal = fragmento.astype(float) * ventana

fft = np.fft.rfft(senal)
magnitud = np.abs(fft)

frecuencias = np.fft.rfftfreq(
    len(fragmento), d=1/frecuencia
)

# 6. Identificacion de picos
picos, _ = find_peaks(magnitud)

picos = picos[
    (frecuencias[picos] >= 100) &
    (frecuencias[picos] <= 2000)
]

orden = np.argsort(magnitud[picos])[::-1]
principales = picos[orden[:10]]

print("\n=== FRECUENCIAS DOMINANTES ===")

for pico in principales:
    print(f"{frecuencias[pico]:.2f} Hz")

# 7. Visualizacion del espectro
plt.figure(figsize=(12, 4))
plt.plot(frecuencias, magnitud)
plt.scatter(
    frecuencias[principales],
    magnitud[principales],
    color="red"
)
plt.xlim(0, 2000)
plt.xlabel("Frecuencia (Hz)")
plt.ylabel("Magnitud")
plt.title("Espectro de frecuencias - FFT")
plt.grid()
plt.tight_layout()

# 8. Mostrar todas las graficas
plt.show()
