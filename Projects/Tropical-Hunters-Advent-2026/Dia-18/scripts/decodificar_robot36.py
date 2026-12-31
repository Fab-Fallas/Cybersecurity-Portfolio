"""Decodificador local SSTV Robot 36 para el laboratorio del día 18.

Dependencias: python -m pip install numpy scipy pillow
Utilización: python decodificar_robot36.py
No modifica el archivo WAV ni sobrescribe un PNG existente.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import wave

import numpy as np
from scipy.signal import hilbert
from PIL import Image

WIDTH, HEIGHT = 320, 240
LINE_TIME = 0.150
TONES = (1100, 1200, 1300, 1900)


def file_hash(path):
    h = sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tone_at(samples, fs, center, duration):
    """Compara la energía de los cuatro tonos candidatos del VIS."""
    a = round((center - duration / 2) * fs)
    b = round((center + duration / 2) * fs)
    if a < 0 or b > len(samples) or b <= a:
        raise ValueError("Ventana fuera de los límites del WAV.")
    x = samples[a:b]
    t = np.arange(len(x)) / fs
    return max(TONES, key=lambda f: abs(np.dot(x, np.exp(-2j * np.pi * f * t))) ** 2)


def validate_vis(samples, fs, start):
    """Confirma la identificación del modo; no busca automáticamente la cabecera."""
    header = start - 0.910
    leaders = [tone_at(samples, fs, header + t, .100) for t in (.150, .460)]
    vis = [tone_at(samples, fs, header + .625 + i * .030, .020) for i in range(10)]
    if leaders != [1900, 1900] or vis[0] != 1200 or vis[-1] != 1200:
        raise ValueError("Cabecera SSTV no confirmada en el instante indicado.")
    if any(f not in (1100, 1300) for f in vis[1:9]):
        raise ValueError("Tonos de datos/paridad VIS inesperados.")
    bits = [int(f == 1100) for f in vis[1:8]]
    parity = int(vis[8] == 1100)
    mode = sum(bit << i for i, bit in enumerate(bits))
    if (sum(bits) + parity) % 2 or mode != 8:
        raise ValueError(f"VIS {mode} o paridad incompatibles con Robot 36.")
    print("Calibracion:", leaders, "Hz")
    print("VIS (LSB primero):", bits, "=", mode, "| Paridad: OK")


def read_frequency(phase, fs, start, duration, pixels):
    """Estima la frecuencia media en el centro de cada intervalo de pixel."""
    centers = start + (np.arange(pixels) + .5) * duration / pixels
    half_window = .35 * duration / pixels
    left = (centers - half_window) * fs
    right = (centers + half_window) * fs
    # Interpolacion sobre la fase continua de la senal analitica.
    def interp(pos):
        i = np.floor(pos).astype(np.int64)
        return phase[i] + (pos - i) * (phase[i + 1] - phase[i])
    return (interp(right) - interp(left)) / (4 * np.pi * half_window)


def as_pixel(freq):
    # El intervalo 1500-2300 Hz representa los niveles 0-255.
    return np.clip(np.rint((freq - 1500) * 255 / 800), 0, 255).astype(np.uint8)


def decode(samples, fs, start):
    # Hilbert: fase analitica; su derivada representa frecuencia instantanea.
    phase = np.unwrap(np.angle(hilbert(samples)))
    y = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    cb = np.zeros_like(y)
    cr = np.zeros_like(y)
    sync_ok = separator_ok = 0

    for row in range(HEIGHT):
        t = start + row * LINE_TIME
        # 9 ms sync + 3 ms porch + 88 ms Y + 4.5 ms separator +
        # 1.5 ms porch + 44 ms crominancia = 150 ms.
        sync = read_frequency(phase, fs, t + .002, .005, 1)[0]
        sep = read_frequency(phase, fs, t + .1005, .003, 1)[0]
        sync_ok += abs(sync - 1200) < 150
        expected_sep = 1500 if row % 2 == 0 else 2300
        separator_ok += abs(sep - expected_sep) < 200

        y[row] = as_pixel(read_frequency(phase, fs, t + .012, .088, WIDTH))
        chroma = as_pixel(read_frequency(phase, fs, t + .106, .044, WIDTH // 2))
        chroma = np.repeat(chroma, 2)

        # Dos filas comparten una muestra de cada componente cromatico.
        if row % 2 == 0:
            cr[row:row + 2] = chroma
        else:
            cb[row - 1:row + 1] = chroma

    print(f"Sincronizacion horizontal aproximada: {sync_ok}/{HEIGHT}")
    print(f"Separadores cromaticos aproximados: {separator_ok}/{HEIGHT}")
    if sync_ok < .9 * HEIGHT or separator_ok < .9 * HEIGHT:
        print("AVISO: alineacion/color posiblemente incorrectos; revisar el PNG.")
    return Image.frombytes("YCbCr", (WIDTH, HEIGHT), np.stack((y, cb, cr), axis=-1).tobytes()).convert("RGB")


def main():
    parser = ArgumentParser(description="Reconstruye una imagen Robot 36 desde un WAV PCM.")
    parser.add_argument("entrada", nargs="?", default="radio_polo_2.wav", type=Path)
    parser.add_argument("--salida", default="imagen_recuperada.png", type=Path)
    parser.add_argument("--inicio", default=4.210, type=float, help="Inicio de la imagen, en segundos.")
    args = parser.parse_args()

    if args.salida.exists():
        raise FileExistsError("La salida existe. Indica otro nombre con --salida.")
    if args.salida.resolve() == args.entrada.resolve():
        raise ValueError("Entrada y salida deben ser archivos distintos.")
    if not np.isfinite(args.inicio) or args.inicio < .910:
        raise ValueError("Instante de inicio no válido.")

    before = file_hash(args.entrada)
    print("SHA256 WAV inicial:", before)
    with wave.open(str(args.entrada), "rb") as w:
        fs = w.getframerate()
        if (w.getnchannels(), w.getsampwidth(), w.getcomptype()) != (1, 2, "NONE"):
            raise ValueError("Se requiere PCM mono de 16 bits.")
        samples = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)

    duration = len(samples) / fs
    print(f"Audio: PCM mono, {fs} Hz, {duration:.6f} s")
    if args.inicio + HEIGHT * LINE_TIME > duration + .5 / fs:
        raise ValueError("No hay 36 segundos completos de imagen desde el inicio indicado.")

    validate_vis(samples, fs, args.inicio)
    image = decode(samples, fs, args.inicio)
    # Verifica que no se haya alterado el original antes de escribir la salida.
    if file_hash(args.entrada) != before:
        raise RuntimeError("El WAV cambió durante el análisis; no se escribirá la imagen.")
    print("Integridad del WAV: SHA256 sin cambios")
    with args.salida.open("xb") as out:
        image.save(out, format="PNG")
    print("Imagen recuperada:", args.salida)
    print(f"Resolucion: {image.width} x {image.height}")
    print("SHA256 PNG:", file_hash(args.salida))


if __name__ == "__main__":
    main()
