import wave
import math
from array import array

with wave.open("radio_polo_2.wav", "rb") as w:
    fs = w.getframerate()
    datos = array("h", w.readframes(w.getnframes()))

def detectar_tono(t, duracion=0.020):
    inicio = round((t - duracion / 2) * fs)
    muestras = datos[inicio:inicio + round(duracion * fs)]

    def potencia(f):
        a = 2 * math.pi * f / fs
        real = sum(x * math.cos(a*i) for i, x in enumerate(muestras))
        imag = sum(x * math.sin(a*i) for i, x in enumerate(muestras))
        return real**2 + imag**2

    return max([1100, 1200, 1300, 1900], key=potencia)

print("Tono 1:", detectar_tono(3.45), "Hz")
print("Tono 2:", detectar_tono(3.75), "Hz")

print("\n=== SECUENCIA VIS ===")
for i in range(10):
    t = 3.925 + i * 0.030
    print(f"{t:.3f} s: {detectar_tono(t)} Hz")