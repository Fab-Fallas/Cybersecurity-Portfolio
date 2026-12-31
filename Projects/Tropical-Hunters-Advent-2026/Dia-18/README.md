# Día 18 — Una foto por radio

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 18/24 |
| Categoría | Forense multimedia / SSTV Robot36 |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: análisis forense de una grabación WAV, identificación de una transmisión SSTV Robot 36 y reconstrucción de una imagen mediante un decodificador local desarrollado para un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Categoría de análisis | Forense multimedia / procesamiento digital de señales |
| Dificultad y autor oficial del reto | No verificados |
| Evidencia original | `radio_polo_2.wav` |
| Entorno | Windows, PowerShell, Audacity 4.0 y Python 3.14 (familia indicada por la ruta de instalación) |
| Resultado histórico | Resuelto; flag aceptada según confirmación del investigador |

## 1. Resumen ejecutivo

El reto presentaba una grabación de audio que, según su narrativa, contenía una melodía inicial seguida de ruidos y tonos utilizados por radioaficionados para transmitir una imagen.

Se registraron el tamaño, la cabecera y el SHA-256 del archivo antes de iniciar el análisis. La estructura RIFF/WAVE correspondía a audio PCM monofónico de 16 bits y 44.100 Hz, con una duración de 40,21 segundos.

Mediante Audacity se identificó una transición evidente entre el segmento inicial y una señal de tonalidades repetitivas. El examen ampliado de la cabecera, la medición de frecuencias y la interpretación del código VIS permitieron confirmar el modo SSTV Robot 36.

En lugar de limitar la investigación a ejecutar un decodificador existente, se desarrolló con asistencia de Nexo un decodificador Python que estimaba las frecuencias del audio y reconstruía los componentes de luminancia y crominancia de la imagen. El script se probó primero con una señal sintética de contenido conocido y, posteriormente, lo ejecuté con la evidencia real.

La ejecución confirmó las 240 sincronizaciones horizontales y los 240 separadores cromáticos mediante verificaciones aproximadas, produjo una imagen PNG RGB de 320 × 240 píxeles, y registró el SHA-256 de los archivos. El hash del WAV no cambió según las comprobaciones del script. Confirmé la aceptación de la flag.

El ejercicio permitió introducir procesamiento digital de señales, identificación de protocolos de radio y reconstrucción de imágenes a partir de una señal de audio, aplicando una metodología de investigación forense.

## 2. Objetivos

- Registrar referencias de integridad del archivo original y conservarlo sin modificaciones.
- Identificar el formato, los parámetros de audio y la duración de la grabación.
- Distinguir visualmente los segmentos musicales y los patrones de tonalidad sospechosos.
- Formular y validar una hipótesis de transmisión SSTV a partir de evidencia técnica.
- Reconocer la cabecera de calibración y comprender el código VIS, el orden de bits y la paridad.
- Desarrollar un instrumento de análisis local que interprete las frecuencias y reconstruya la imagen.
- Validar el decodificador con datos sintéticos y comprobar su comportamiento sobre la evidencia del reto.
- Registrar la evidencia derivada, sus dimensiones, su SHA-256 y las limitaciones de la extracción.

## 3. Preservación e inventario de evidencias

El registro inicial se realizó mediante PowerShell, antes de la interpretación de la señal:

```powershell
Get-FileHash .\radio_polo_2.wav -Algorithm SHA256
Get-Item .\radio_polo_2.wav | Select-Object Name, Length
Format-Hex .\radio_polo_2.wav | Select-Object -First 4
```

| Evidencia | Estado y finalidad |
|---|---|
| `radio_polo_2.wav` | Grabación original, utilizada como entrada de solo lectura |
| `analizar_vis.py` | Script auxiliar para comprobar tonos candidatos y analizar el código VIS |
| `decodificar_robot36.py` | Decodificador local desarrollado con asistencia de Nexo |
| `imagen_recuperada.png` | Imagen derivada, reconstruida a partir de la señal SSTV |
| Capturas de PowerShell | Registro de hashes, cabecera, frecuencias, validaciones y ejecución |
| Capturas de Audacity 4.0 | Evidencia visual de la forma de onda, espectrograma y ampliación de la cabecera |
| Captura de la imagen recuperada | Evidencia visual del resultado; conservada en privado |

**SHA-256 de radio_polo_2.wav:**

```text
6F390A7B4262009EFC9132BDC515CDBE289BC82704D4C55946FE9179F28AB924
```

| Parámetro | Resultado |
|---|---:|
| Tamaño del archivo | 3.546.566 bytes |
| Tamaño del bloque data | 3.546.522 bytes |
| Muestras PCM | 1.773.261 |
| Muestras por segundo | 44.100 |
| Duración calculada | 40,21 s |

El decodificador volvió a calcular el SHA-256 al iniciar y después de leer y procesar el WAV, antes de guardar el derivado. La salida registrada indica que el hash se mantuvo sin cambios; el valor inicial de esa ejecución coincide con la medición de PowerShell.

La comparación permite verificar la conservación del contenido respecto de la referencia registrada durante el ejercicio. No se dispone de un hash oficial de distribución, de una cadena de custodia completa ni de los archivos binarios para una comprobación independiente en esta revisión. Los valores de la evidencia real se transcribieron de las capturas registradas durante la sesión.

![Registro de la huella, tamaño y cabecera del WAV.](capturas/Dia-18-02.webp)

*Registro de la huella, tamaño y cabecera del WAV.*

## 4. Análisis inicial del formato e hipótesis

### Identificación de la estructura RIFF/WAVE

La inspección hexadecimal reveló la firma esperada para un archivo WAV:

```text
52 49 46 46 BE 1D 36 00 57 41 56 45 66 6D 74 20
```

| Campo observado | Interpretación |
|---|---|
| 52 49 46 46 | Firma RIFF |
| 57 41 56 45 | Identificador WAVE |
| 66 6D 74 20 | Bloque fmt |
| 01 00 | Identificador de codificación PCM |
| 01 00 | Un canal (mono) |
| 44 AC 00 00 | Frecuencia de muestreo: 44.100 Hz, little endian |
| 88 58 01 00 | Tasa de datos: 88.200 bytes/s |
| 02 00 | Alineación de bloque: 2 bytes |
| 10 00 | Profundidad de muestra: 16 bits |
| 64 61 74 61 | Bloque data |
| 9A 1D 36 00 | Longitud del bloque data: 3.546.522 bytes |

Los parámetros son coherentes entre sí: 44.100 muestras por segundo multiplicadas por 2 bytes por muestra y 1 canal equivalen a 88.200 bytes por segundo. Al dividir la longitud del bloque data entre esta tasa se obtiene una duración de 40,21 segundos.

La firma coincidía con la extensión declarada. Esto permite reconocer el contenedor, pero no demuestra que todo su contenido carezca de datos insertados o que se trate únicamente de música.

### Hipótesis de análisis

La pista narrativa relacionada con la transmisión de imágenes por radio orientó el análisis inicial. Identifiqué correctamente que la evidencia era audio y que posiblemente transportaba una imagen.

| Hipótesis | Criterio inicial | Resultado |
|---|---|---|
| SSTV (Slow Scan Television) | Referencia a radioaficionados, tonos y transmisión de imágenes | Confirmada por la cabecera VIS y la reconstrucción |
| Imagen representada directamente en un espectrograma | Posible codificación visual mediante variaciones de frecuencia | No fue necesaria para recuperar la imagen |
| Inserción de datos en bits menos significativos (LSB) | Posible técnica de esteganografía de audio | No investigada en profundidad; no necesaria para la resolución |
| Código Morse u otra señal digital simple | Presencia de tonos repetitivos | No necesario para explicar el hallazgo principal |

No se debe confundir una técnica de transmisión de información mediante una señal de audio con cifrado o esteganografía. SSTV transporta información visual mediante tonos; el protocolo no garantiza confidencialidad ni ocultamiento de la existencia del mensaje.

## 5. Análisis temporal y espectral con Audacity

Se importó el WAV en Audacity 4.0 y se observaron sus representaciones de forma de onda y espectrograma. Detecté de manera directa una transición clara entre los segmentos de audio.

| Representación | Utilidad |
|---|---|
| Forma de onda | Muestra la amplitud de las muestras respecto al tiempo |
| Espectrograma | Representa la distribución de energía entre frecuencias a lo largo del tiempo |

El marcador inicial de la captura se situaba alrededor de 3,21 segundos. La ampliación posterior permitió estimar con mayor precisión el comienzo de la cabecera alrededor de los 3,30 segundos.

Se observó un segmento inicial de tonos de menor duración, seguido de dos tramos horizontales de aproximadamente 300 ms y de un patrón de cambios de frecuencia repetitivos. La comparación visual respaldó la hipótesis de una transmisión SSTV de modo corto.

La frecuencia exacta no se determinó únicamente por la altura de las líneas en las capturas, que no mostraban una escala de frecuencias suficientemente detallada. Fue necesario realizar una medición numérica de los tonos.

![Vista espectral del audio utilizada para estudiar la señal.](capturas/Dia-18-03.webp)

*Vista espectral del audio utilizada para estudiar la señal.*

## 6. Identificación de la cabecera y del modo SSTV

SSTV (Slow Scan Television) permite representar imágenes a través de señales de audio. Los modos convencionales emplean una cabecera de calibración y un código de identificación de modo denominado VIS (Vertical Interval Signal o Vertical Interval Signaling).

La documentación técnica consultada describe una secuencia de calibración de 610 ms, seguida por diez símbolos de 30 ms: inicio, siete bits de datos en orden LSB primero, un bit de paridad par y final.

### Comprobación cuantitativa de tonos

Se preparó un script auxiliar que leía las muestras PCM y comparaba la energía correspondiente a varias frecuencias candidatas mediante correlación con funciones sinusoidales y cosenoidales. El procedimiento es equivalente a evaluar componentes frecuenciales discretas en ventanas temporales seleccionadas.

| Frecuencia candidata | Función en la cabecera convencional |
|---|---|
| 1900 Hz | Calibración |
| 1200 Hz | Inicio y fin del VIS; interrupción breve de calibración |
| 1100 Hz | Bit lógico 1 |
| 1300 Hz | Bit lógico 0 |

Las mediciones de los dos tonos principales devolvieron 1900 Hz. La lectura de diez ventanas consecutivas identificó los símbolos de inicio y final, siete bits de datos y el bit de paridad. Interpretando los siete bits con el menos significativo primero, el código resultó ser 8 en decimal. La comprobación de paridad par fue satisfactoria.

Estos resultados verifican el modo Robot 36 de manera mucho más sólida que una comparación basada únicamente en la duración. La breve separación entre los tonos de calibración se incluyó en el modelo temporal; no se registró una medición independiente de su frecuencia en las capturas del script auxiliar.

| Validación | Resultado |
|---|---|
| Dos tonos principales de 1900 Hz | Confirmados |
| Símbolos de inicio y final | 1200 Hz |
| Código VIS interpretado | 8 |
| Paridad | Correcta |
| Modo correspondiente según especificación | Robot 36 Color |
| Duración nominal de datos de imagen | 36 segundos |
| Resolución nominal | 320 × 240 píxeles |

La duración del segmento de imagen también era coherente con el modo identificado. Se estimó que la cabecera finalizaba alrededor de 4,21 s; al restar este instante de los 40,21 s totales, el segmento restante correspondía a 36 segundos.

El instante de comienzo es un parámetro utilizado en este análisis, no una propiedad universal de las grabaciones Robot 36.

## 7. Desarrollo del decodificador local

Elegí desarrollar un decodificador propio de laboratorio en lugar de utilizar exclusivamente un programa SSTV existente. Se diseñó el script con asistencia de Nexo, a partir de la especificación técnica del modo y de los resultados obtenidos en el análisis anterior.

### Arquitectura de procesamiento

1. Validación del contenedor PCM monofónico de 16 bits y de la duración disponible.
2. Cálculo inicial del SHA-256 del audio.
3. Comprobación de los tonos de calibración, código VIS y paridad.
4. Estimación de la fase de la señal analítica mediante la transformada de Hilbert.
5. Estimación de la frecuencia a partir de la diferencia de fase en intervalos correspondientes a los píxeles.
6. Reconstrucción de las líneas de luminancia y de los componentes alternados de crominancia.
7. Validación aproximada de los tonos de sincronización y de separación cromática.
8. Conversión de los componentes reconstruidos al espacio RGB y generación de un PNG independiente.
9. Nueva comprobación del SHA-256 del WAV, creación exclusiva del PNG y registro de su SHA-256.

### Estructura de una línea Robot 36

El modo identificado transmite 240 líneas de 150 ms cada una. La duración total de los datos de imagen es, por tanto, 36 s.

| Componente | Duración nominal | Función |
|---|---:|---|
| Pulso de sincronización horizontal | 9 ms | Alineación temporal de la línea |
| Transición inicial (porch) | 3 ms | Separación respecto de los datos de imagen |
| Luminancia (Y) | 88 ms | Información de brillo |
| Separador de crominancia | 4,5 ms | Identificación del componente de color alternado |
| Transición de crominancia | 1,5 ms | Separación respecto del componente cromático |
| Crominancia | 44 ms | Información de color |
| **Total** | **150 ms** | **Una línea de imagen** |

La frecuencia de los datos de imagen representa niveles de luminancia o crominancia dentro del intervalo nominal 1500–2300 Hz. El decodificador convierte dichas frecuencias en valores de píxel entre 0 y 255, utilizando los niveles centrales de cada intervalo temporal.

El modo intercala dos componentes cromáticos (diferencias de color). El decodificador reconstruye estas componentes alternadas, las comparte entre pares de filas y repite las muestras de crominancia horizontalmente. Finalmente, convierte el resultado YCbCr a RGB utilizando Pillow. Esta es una reconstrucción aproximada acorde con la resolución cromática reducida del modo; no es una extracción sin pérdidas del archivo gráfico de origen.

### Entorno

Las dependencias utilizadas para la ejecución fueron:

| Herramienta | Versión observada | Función |
|---|---|---|
| Python | Familia 3.14, 64 bits, según ruta de instalación | Ejecución del decodificador |
| NumPy | 2.5.5 | Arreglos numéricos y operaciones vectorizadas |
| SciPy | 1.18.1 | Transformada de Hilbert y procesamiento de la señal |
| Pillow | 13.0.0 | Construcción, conversión de color y guardado de la imagen |

Los paquetes ya estaban disponibles en el entorno de análisis, según la salida de pip. El ejecutable no requiere un servicio externo ni transmite la señal a terceros.

El script emplea un instante de inicio derivado del análisis del archivo, configurable por parámetro, y verifica la alineación a partir de ese punto. No realiza búsqueda automática de una transmisión, corrección de desfase de reloj, compensación robusta de ruido ni detección general de todos los modos SSTV.

El código completo y el comando de ejecución sobre la evidencia del reto se conservan como material privado del laboratorio. El write-up destinado al portafolio describe los principios, parámetros observados y validaciones, sin adjuntar una solución lista para ejecutar.

## 8. Validación experimental y recuperación de la imagen

### Prueba controlada previa

Antes de compartir el decodificador, Nexo generó y procesó en su entorno una señal sintética Robot 36 con barras de color de contenido conocido y una variación de luminancia. La señal se construyó con intervalos de duración nominal y fase continua, incluyendo una cabecera válida.

| Prueba sintética | Resultado |
|---|---|
| Identificación de VIS 8 y paridad | PASS |
| Sincronizaciones horizontales aproximadas | 240/240 |
| Separadores cromáticos aproximados | 240/240 |
| Dimensiones del PNG reconstruido | 320 × 240 |
| Error absoluto medio RGB (escala 0–255) | 0,90135 |
| Mediana del error absoluto RGB | 0 |
| Comparación del SHA-256 del WAV | Sin cambios |
| Protección frente a sobrescritura del PNG | PASS |

El error medido corresponde únicamente a la imagen sintética de prueba, no a la evidencia del reto. No constituye una estimación general del rendimiento ante señales de radio reales, interferencias, desfases o imágenes arbitrarias. La prueba fue realizada por el asistente; no se atribuye al investigador como una prueba ejecutada personalmente.

### Ejecución sobre la evidencia del reto

Posteriormente, ejecuté el decodificador sobre el archivo original en mi entorno Windows. La salida registrada mostró:

| Comprobación | Resultado observado |
|---|---|
| Audio | PCM mono, 44.100 Hz, 40,210000 s |
| Calibración | 1900 Hz en ambos tonos comprobados |
| Código VIS | 8, Robot 36 |
| Paridad | OK |
| Sincronización horizontal aproximada | 240/240 |
| Separadores cromáticos aproximados | 240/240 |
| Integridad del WAV | SHA-256 sin cambios |
| Archivo de salida | imagen_recuperada.png |
| Resolución | 320 × 240 píxeles |
| Interpretación visual | Imagen legible y coherente con el escenario |
| Flag | Aceptada, según confirmación del investigador |
| Pieza narrativa | Conservada en el registro privado |

**SHA-256 de imagen_recuperada.png:**

```text
657BD980C4E93E98050233EBE43059766424045FF23622D311C7817065E4309B
```

El resultado fue abierto mediante el visor de imágenes y aporté una captura legible. La coincidencia entre la identificación del protocolo, la medición de sincronización, la imagen reconstruida y la aceptación de la flag respalda la validez de la solución.

Las cifras 240/240 corresponden a comprobaciones de frecuencia dentro de tolerancias definidas por el programa. No son una verificación criptográfica de cada píxel ni una comparación byte a byte con la imagen que se utilizó para generar originalmente el WAV.

La imagen aportó una pista visual de carácter narrativo para correlacionar con hallazgos de días anteriores. Sus elementos específicos, la flag, la pieza y la captura no se reproducen en esta versión del informe para evitar revelar la resolución durante el evento.

## 9. Aplicación en el mundo real: análisis defensivo de señales

El valor defensivo de esta metodología reside en comprender el formato y el protocolo antes de interpretar un flujo de información desconocido. Los medios de audio pueden transportar datos además de voz o música. La presencia de un canal de transporte alternativo puede ser relevante en una investigación autorizada, pero no constituye por sí sola evidencia de actividad maliciosa.

| Riesgo o escenario | Recomendación defensiva |
|---|---|
| Artefactos multimedia de procedencia desconocida | Conservar el original, registrar hashes y analizar copias o entradas de solo lectura |
| Información transportada en señales no esperadas | Examinar patrones temporales y frecuenciales, y contrastarlos con protocolos conocidos |
| Confusión entre modulación, cifrado y esteganografía | Clasificar por su funcionamiento observado y no por su apariencia o nomenclatura |
| Posible canal alternativo de salida de datos | Correlacionar con contexto, políticas, registros de acceso y autorización; evitar atribuciones basadas solo en la señal |
| Decodificadores de terceros no evaluados | Usar software de procedencia conocida, entornos aislados según el riesgo y dependencias revisadas |
| Interpretación de una imagen recuperada | Contrastar el contenido con fuentes independientes antes de afirmar su autenticidad o atribuir una ubicación |
| Automatización del análisis | Validar el método con datos conocidos, registrar errores y tolerancias, y conservar los resultados reproducibles |

La monitorización de canales de comunicación debe realizarse exclusivamente sobre sistemas o señales cuya inspección esté autorizada, de acuerdo con las políticas aplicables. SSTV es un protocolo con usos legítimos; su detección no equivale a un incidente de seguridad.

Desde una perspectiva de confidencialidad, la modulación SSTV no sustituye a mecanismos criptográficos adecuados. Si una organización necesita proteger información transmitida, debe aplicar controles de cifrado, gestión de claves y autenticación apropiados al canal y a sus obligaciones.

## 10. Aprendizajes, evolución y áreas de mejora

### Aportes y aprendizajes propios

- Preservó el archivo original y registró su SHA-256 antes de iniciar la investigación.
- Reconoció la posible existencia de una imagen dentro de una señal de audio a partir del enunciado.
- Identificó visualmente la transición entre los dos segmentos mediante Audacity.
- Amplió el espectrograma para examinar la zona de cambio.
- Ejecutó las comprobaciones de frecuencia y proporcionó resultados para interpretar el protocolo.
- Eligió la vía de reconstrucción mediante un decodificador propio de laboratorio y ejecutó la herramienta en su equipo.
- Abrió y verificó la imagen recuperada, conservó la salida del decodificador y confirmó la aceptación de la flag.

El análisis matemático de la cabecera, la asociación entre VIS 8 y Robot 36 y el diseño del decodificador se realizaron con guía y asistencia técnica. No se atribuye al autor un dominio autónomo completo del procesamiento digital de señales ni la implementación independiente de la transformada de Hilbert.

### Registro de áreas de mejora

| Concepto | Situación observada | Refuerzo recomendado |
|---|---|---|
| Modulación frente a esteganografía | La primera descripción interpretaba la imagen como oculta; el análisis confirmó una técnica de transmisión | Distinguir transporte, ocultamiento, codificación y cifrado con ejemplos de cada concepto |
| Lectura de espectrogramas | Se reconoció el cambio temporal de manera directa, pero la frecuencia exacta requirió un script | Ajustar escalas, resolución temporal y frecuencial, y aprender a medir tonos en Audacity |
| Reconocimiento de protocolos | La hipótesis SSTV fue desarrollada con ayuda | Practicar identificación por firmas temporales y frecuenciales usando señales de prueba conocidas |
| Orden de bits y paridad | La interpretación del código VIS fue guiada | Practicar conversiones binarias LSB/MSB y comprobaciones de paridad par e impar |
| Procesamiento digital de señales | El método de estimación de frecuencia y la implementación se proporcionaron con asistencia | Estudiar muestreo, frecuencia, fase, FFT, señal analítica y estimación de frecuencia instantánea |
| Reconstrucción de color | Se utilizó un modelo de luminancia y crominancia con guía | Comparar RGB y YCbCr y experimentar con submuestreo cromático en imágenes de prueba |
| Validación y reproducibilidad | Se conservó la evidencia y se verificó el resultado | Automatizar informes, calcular hashes del script, registrar versiones exactas y ampliar pruebas negativas |
| Robustez del decodificador | Se utilizó una grabación limpia con inicio conocido | Investigar detección automática VIS, sincronización por línea, ruido, deriva y señales incompletas |

### Evolución respecto a retos anteriores

Este reto amplía el aprendizaje previo de análisis de contenedores, extracción de datos, recuperación de contenido, ingeniería inversa y scripting. En este caso, no me enfrenté principalmente a un cifrado ni a un archivo eliminado, sino a un protocolo que representa información visual mediante una señal.

La competencia a desarrollar es el razonamiento basado en evidencia: plantear una hipótesis, seleccionar mediciones que puedan confirmarla o refutarla, y validar que la transformación reconstruya un contenido coherente.

## 11. Limitaciones y conclusión

### Limitaciones

- El WAV y el PNG reales no se recibieron para un análisis binario independiente. Los resultados se documentan a partir de las capturas y confirmaciones del investigador.
- No se dispone de un hash oficial del archivo distribuido ni de la imagen original previa a su modulación.
- Las mediciones de sincronización y frecuencia utilizan ventanas temporales y tolerancias. No demuestran una reconstrucción perfecta de todos los píxeles.
- No se ha evaluado la resistencia del decodificador ante ruido significativo, desplazamientos de frecuencia, pérdida de sincronización, variaciones de reloj o modos SSTV distintos de Robot 36.
- La prueba sintética previa acredita el comportamiento bajo sus condiciones controladas, no una garantía general sobre otras señales. No se midió un error de imagen en la evidencia real por falta de una referencia gráfica original.
- La información visual obtenida pertenece a la narrativa del CTF y no acredita por sí sola la procedencia, autenticidad ni ubicación exacta de un hecho real.
- Por respeto al evento y para mantener un portafolio profesional, se omiten el código completo de resolución, la flag, la pieza narrativa y el contenido visual específico.

### Conclusión

Se confirmó que la grabación analizada transportaba una imagen mediante SSTV Robot 36. La identificación se sustentó en el formato PCM, el análisis espectral, la medición de tonos de calibración, el código VIS con paridad válida y la duración nominal de los datos. Se implementó y probó un decodificador local especializado, con el cual el investigador recuperó una imagen legible de 320 × 240 píxeles y verificó que el SHA-256 del audio original se mantuviera sin cambios.

La aceptación de la flag confirma la resolución del reto. El aprendizaje principal fue distinguir una técnica de transmisión de una técnica de ocultamiento o cifrado, y comprender cómo las características medibles de una señal permiten reconstruir la información que transporta.

### Referencias técnicas consultadas

- [SSTV Description and Mode Specifications (Dayton Paper)](https://www.classicsstv.com/downloads/daytonpaper.pdf) — calibración, VIS y estructura temporal de Robot 36.
- [SSTV Handbook](https://www.sstv-handbook.com/download/sstv-handbook.pdf) — identificación de los modos SSTV, resolución, código VIS y duración.
- [NORAC — Guide: SSTV](https://norac.bc.ca/index.php/instruction-guides/730-guide-sstv) — descripción del encabezado, transmisión de bits y líneas de imagen.

Estas referencias se utilizaron para contrastar los parámetros del protocolo; la aplicación y los resultados del caso se sustentan en la evidencia recogida durante el ejercicio.

---

*Documento elaborado para el registro de aprendizaje y el portafolio técnico de Fabián Fallas Mena. El ejercicio se realizó en un entorno de CTF autorizado; no se publican secretos ni soluciones completas.*

---

## Nota sobre evidencias omitidas

Se omite imagen_recuperada.png: la imagen decodificada muestra la flag en texto.

## Código de análisis local

- [`analizar_vis.py`](scripts/analizar_vis.py)
- [`decodificar_robot36.py`](scripts/decodificar_robot36.py)

Los scripts requieren las evidencias autorizadas originales y pueden generar resultados locales que no deben publicarse. Consulta [la guía de scripts](../docs/SCRIPTS.md).

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
