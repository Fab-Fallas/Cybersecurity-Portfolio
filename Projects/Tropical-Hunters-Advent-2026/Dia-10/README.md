# Día 10 — Villancico con tonos

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 10/24 |
| Categoría | Misc / Procesamiento de señales (DTMF) |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Identificación del caso

| **Campo**     | **Detalle**                    |
|---------------|--------------------------------|
| Identificador | TH2026-D10-AUDIO-FORENSICS     |
| Evento        | Adviento Tropical Hunters 2026 |
| Categoría     | MISC                           |
| Dificultad    | Fácil                          |
| Puntuación    | 100 puntos                     |
| Estado        | Cerrado                        |
| Resultado     | Exitoso                        |

## 2. Descripción del incidente

Se reportó una transmisión radiofónica no programada durante la
madrugada. La grabación contenía un villancico acompañado de pitidos
aparentemente ajenos a la composición musical.

El objetivo de la investigación consistió en determinar si dichos
sonidos correspondían a interferencias accidentales o a un mecanismo de
comunicación encubierta, recuperar el posible mensaje e identificar
información relacionada con el destino de Santa.

## 3. Hipótesis iniciales

- Interferencia accidental durante la transmisión.

- Manipulación deliberada de la señal de audio.

- Comunicación encubierta mediante tonos de frecuencia.

- Posible compromiso de un dispositivo o infraestructura de transmisión.

Las hipótesis fueron evaluadas progresivamente, evitando atribuir un
ataque sin evidencia técnica suficiente.

## 4. Identificación y preservación de la evidencia

| **Propiedad**          | **Valor**       |
|------------------------|-----------------|
| Archivo                | radio_polo.wav  |
| Tamaño                 | 2.394.674 bytes |
| Formato                | RIFF/WAVE       |
| Codificación           | PCM             |
| Canales                | 1 (mono)        |
| Frecuencia de muestreo | 22.050 Hz       |
| Profundidad            | 16 bits         |
| Cantidad de muestras   | 1.197.315       |
| Duración               | 54,3 segundos   |
| Tasa de bytes          | 44.100 bytes/s  |

**SHA256 inicial:**

B2E10E2FF5FD25710F354FDB37CE3113A43F9210310D60929F0D1DA982766F6C

Comandos utilizados:

```powershell
Get-Item .\radio_polo.wav | Select-Object Name, Length

Get-FileHash .\radio_polo.wav -Algorithm SHA256

Format-Hex .\radio_polo.wav | Select-Object -First 4
```

![Registro de tamaño, SHA-256 y estructura RIFF/WAVE del audio.](capturas/Dia-10-03.webp)

*Registro de tamaño, SHA-256 y estructura RIFF/WAVE del audio.*

## 5. Análisis del encabezado hexadecimal

| **Offset** | **Bytes**   | **Interpretación**              |
|------------|-------------|---------------------------------|
| 0x00       | 52 49 46 46 | Firma RIFF                      |
| 0x04       | 2A 8A 24 00 | Tamaño RIFF: 2.394.666 bytes    |
| 0x08       | 57 41 56 45 | Identificador WAVE              |
| 0x0C       | 66 6D 74 20 | Bloque fmt                      |
| 0x10       | 10 00 00 00 | Tamaño del bloque fmt: 16 bytes |
| 0x14       | 01 00       | Formato PCM                     |
| 0x16       | 01 00       | Canal mono                      |
| 0x18       | 22 56 00 00 | Frecuencia: 22.050 Hz           |
| 0x1C       | 44 AC 00 00 | Tasa: 44.100 bytes/s            |
| 0x20       | 02 00       | Alineación de bloque: 2 bytes   |
| 0x22       | 10 00       | Profundidad: 16 bits            |
| 0x24       | 64 61 74 61 | Bloque data                     |
| 0x28       | 06 8A 24 00 | Datos de audio: 2.394.630 bytes |

La estructura del encabezado resultó coherente con el tamaño y las
características del archivo.

## 6. Inspección auditiva y espectral

Durante la reproducción se identificaron múltiples pitidos similares a
los producidos por un teclado telefónico.

Se utilizó Audacity para inspeccionar el espectrograma, identificando
bandas de frecuencia diferenciadas de los componentes musicales.

La presencia aparente de dos frecuencias simultáneas permitió formular
la hipótesis de una señal DTMF (Dual-Tone Multi-Frequency).

## 7. Desarrollo de una herramienta de análisis

Se desarrolló el script analizador_audio.py utilizando Python y las
bibliotecas NumPy, SciPy y Matplotlib.

La herramienta permitió:

- Leer las muestras PCM.

- Corroborar los parámetros del encabezado WAV.

- Representar la forma de onda completa.

- Seleccionar fragmentos temporales.

- Aplicar una transformada rápida de Fourier (FFT).

- Identificar y visualizar las frecuencias dominantes.

La forma de onda presentó tres regiones diferenciadas:

| **Región** | **Intervalo aproximado** | **Amplitud máxima** |
|------------|--------------------------|---------------------|
| Inicial    | 0–3 s                    | ±8.500              |
| Intermedia | 3–51,3 s                 | ±23.000             |
| Final      | 51,3–54,3 s              | ±8.500              |

El incremento de amplitud coincidió con la región de interés
identificada durante la inspección espectral.

## 8. Identificación manual de DTMF

Se seleccionó un fragmento comprendido entre los segundos 3,1 y 3,2.

| **Parámetro**       | **Valor** |
|---------------------|-----------|
| Índice inicial      | 68.355    |
| Índice final        | 70.560    |
| Muestras analizadas | 2.205     |
| Duración            | 100 ms    |
| Resolución FFT      | 10 Hz     |

Las frecuencias dominantes fueron:

940, 1340, 220, 200, 1180, 1130, 720, 660, 1600 y 1670 Hz.

Los dos picos principales coincidieron aproximadamente con frecuencias
estándar DTMF.

| **Frecuencia observada** | **Referencia DTMF** | **Diferencia** |
|--------------------------|---------------------|----------------|
| 940 Hz                   | 941 Hz              | 1 Hz           |
| 1340 Hz                  | 1336 Hz             | 4 Hz           |

La combinación de ambas frecuencias corresponde al símbolo 0.

Este hallazgo proporcionó evidencia técnica para continuar con la
decodificación automatizada.

## 9. Desarrollo del decodificador DTMF

Se desarrolló una segunda herramienta denominada decodificador_dtmf.py.

El algoritmo implementó:

1.  Segmentación temporal de la señal.

2.  Aplicación de una ventana Hann.

3.  Transformada rápida de Fourier.

4.  Evaluación de las ocho frecuencias estándar DTMF.

5.  Validación de magnitud, equilibrio y dominancia.

6.  Identificación de símbolos mediante una matriz DTMF.

7.  Agrupación de detecciones consecutivas.

8.  Reconstrucción de la secuencia transmitida.

**Configuración experimental:**

| **Parámetro**                    | **Valor** |
|----------------------------------|-----------|
| Ventana                          | 40 ms     |
| Avance nominal                   | 10 ms     |
| Solapamiento aproximado          | 75 %      |
| Tamaño FFT                       | 8192      |
| Tolerancia de frecuencia         | ±25 Hz    |
| Umbral mínimo de magnitud        | 150.000   |
| Relación mínima entre tonos      | 0,35      |
| Factor de dominancia             | 1,8       |
| Detecciones consecutivas mínimas | 3         |

Estos parámetros fueron seleccionados experimentalmente para la
evidencia analizada. No constituyen una calibración universal de un
decodificador DTMF.

## 10. Resultados de la decodificación

| **Indicador**                   | **Resultado** |
|---------------------------------|---------------|
| Símbolos recuperados            | 345           |
| Primera detección               | 2,983 s       |
| Última detección                | 51,144 s      |
| Duración estimada por detección | 80–100 ms     |
| Delimitador de inicio           | \#            |
| Delimitador de cierre           | \#            |
| Separador                       | *            |

Fragmento de la secuencia recuperada:

\#078*111*115*032*118*101*109*111*115*032...

Se identificaron grupos de tres dígitos compatibles con ASCII decimal.

La estructura completa fue validada mediante el script, comprobando los
delimitadores, la longitud de los grupos y el rango de valores ASCII.

## 11. Mensaje recuperado

Nos vemos donde hace frio en el tropico | TH{REDACTED}
| Pieza 10/24 | *(redactado)* |
**Caracteres recuperados:** 86.

**Flag:** TH{REDACTED}

**Pieza narrativa 10/24:** y

## 12. Verificación final de integridad

Se calculó nuevamente el hash SHA256 de la evidencia original.

**SHA256 final:**

B2E10E2FF5FD25710F354FDB37CE3113A43F9210310D60929F0D1DA982766F6C

**Comparación inicial/final:** Coincidente.

**Resultado de integridad:** PASS.

La coincidencia demuestra que el contenido del archivo no sufrió cambios
detectables entre ambas verificaciones.

## 13. Herramientas utilizadas

- Windows PowerShell.

- Audacity.

- Python.

- NumPy.

- SciPy.

- Matplotlib.

- Analizador espectral de desarrollo propio.

- Decodificador DTMF de desarrollo propio.

## 14. Competencias desarrolladas

- Análisis forense de archivos de audio.

- Interpretación de encabezados RIFF/WAVE.

- Procesamiento digital de señales.

- Análisis en los dominios del tiempo y la frecuencia.

- Transformada rápida de Fourier.

- Identificación y decodificación DTMF.

- Conversión de ASCII decimal.

- Automatización de procedimientos forenses.

- Verificación de integridad mediante SHA256.

- Troubleshooting de herramientas Python.

## 15. Limitaciones de la investigación

La evidencia permitió confirmar la existencia de un mensaje codificado
mediante tonos DTMF superpuestos al audio.

Sin embargo, no permitió determinar:

- El mecanismo utilizado para acceder a la infraestructura radiofónica.

- La existencia de una vulnerabilidad IoT específica.

- La identidad del responsable.

- La ubicación geográfica exacta del destino.

- La fiabilidad del decodificador frente a otras grabaciones no
  evaluadas.

## 16. Conclusión

La investigación permitió recuperar exitosamente una comunicación
encubierta mediante una combinación de modulación DTMF y codificación
ASCII decimal.

El desarrollo de herramientas propias permitió completar el análisis sin
depender de decodificadores externos, aplicando fundamentos matemáticos
y técnicas de procesamiento digital de señales.

La flag fue aceptada por la plataforma y la integridad de la evidencia
original fue verificada satisfactoriamente.

**Estado final: CASO CERRADO — PASS.**

## Código de análisis local

- [`analizador_audio.py`](scripts/analizador_audio.py)
- [`decodificador_dtmf.py`](scripts/decodificador_dtmf.py)

Los scripts requieren las evidencias autorizadas originales y pueden generar resultados locales que no deben publicarse. Consulta [la guía de scripts](../docs/SCRIPTS.md).

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
