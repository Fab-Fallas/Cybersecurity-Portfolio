# Día 14 — Rescate en carbón

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 14/24 |
| Categoría | Criptografía aplicada / Forensics |
| Dificultad | Media |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: análisis de una nota de extorsión y recuperación forense de un archivo transformado mediante XOR en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Categoría de análisis | Criptografía aplicada / análisis forense de archivos |
| Dificultad y autor del reto | No verificados |
| Evidencias originales | NOTA_RESCATE.txt y prueba_de_vida.png.carbon |
| Entorno | Windows y PowerShell |
| Resultado histórico | Resuelto; flag aceptada según confirmación del investigador |

## 1. Resumen ejecutivo

Se investigó un escenario de extorsión en el que los autores de una nota de rescate exigían un pago y afirmaban haber retenido a Santa. Adjuntaron un archivo con doble extensión, supuestamente una prueba de vida, e indicaron que había sido cifrado con un sistema reutilizado de nueve letras.

Se calcularon los hashes de ambas evidencias originales antes de examinar su contenido. La inspección hexadecimal del archivo mostró que sus bytes iniciales no coincidían con la firma de PNG esperada. Se formuló la hipótesis de una transformación XOR con clave repetitiva y se contrastó mediante análisis de texto conocido.

La clave candidata se recuperó comparando bytes cifrados con bytes previsibles de la estructura de un PNG. A partir de ella se reconstruyó una imagen independiente, cuya cabecera, bloques y dimensiones fueron coherentes con PNG. La imagen pudo visualizarse, se registró el SHA-256 del archivo reconstruido y la plataforma aceptó la flag recuperada.

La reconstrucción se realizó sin pagar el rescate simulado y sin modificar intencionadamente las evidencias originales. La recuperación del archivo no demuestra la autenticidad de la supuesta prueba de vida ni confirma por sí sola las afirmaciones de los atacantes.

## 2. Objetivos

- Preservar referencias de integridad de los archivos originales.
- Evaluar las exigencias y afirmaciones contenidas en la nota de rescate.
- Identificar anomalías en nombres, extensiones y firmas de archivos.
- Formular y validar una hipótesis criptográfica mediante evidencia observable.
- Recuperar el archivo de forma local, generando un derivado independiente.
- Contrastar el formato y la legibilidad de la evidencia recuperada.
- Diferenciar integridad, confidencialidad y autenticidad.
- Extraer aprendizajes aplicables a investigaciones de ransomware y extorsión.

## 3. Preservación de evidencias

Antes de examinar el contenido de los archivos se calculó SHA-256 utilizando PowerShell:

```powershell
Get-FileHash .\NOTA_RESCATE.txt, .\prueba_de_vida.png.carbon -Algorithm SHA256
```

| Evidencia | Función |
|---|---|
| `NOTA_RESCATE.txt` | Nota con demandas, afirmaciones y pista sobre la transformación |
| `prueba_de_vida.png.carbon` | Archivo original de interés, con firma inicialmente no reconocible como PNG |
| `prueba_recuperada.png` | Imagen derivada de la recuperación; se generó separadamente |
| Capturas de PowerShell y de la imagen | Documentación de hashes, análisis hexadecimal y resultado |

**SHA-256 de NOTA_RESCATE.txt (registrado durante la investigación):**

```text
F3879FD57AEF94CBC751E6F3B4C17F781FDF298BB330DCB5786AF75E94026BAD
```

**SHA-256 de prueba_de_vida.png.carbon (registrado durante la investigación):**

```text
3DD1C089BFCC497859F81CA8BD8F4C36491234659A6FC89592158C348C78C576
```

El hash inicial de cada archivo proporciona una referencia para detectar modificaciones posteriores. No se cuenta con hashes oficiales de referencia, con una segunda comprobación de los originales al finalizar ni con una cadena de custodia formal. Los valores anteriores proceden de las capturas de trabajo y no fueron verificados independientemente.

## 4. Análisis inicial y formulación de hipótesis

La nota se inspeccionó como texto mediante Get-Content, sin ejecutar contenido:

```powershell
Get-Content .\NOTA_RESCATE.txt
```

| Elemento | Hallazgo observado |
|---|---|
| Demanda | Mil galletas de jengibre, entrega del trineo con tanque lleno y exclusión de Krampus de la lista de traviesos |
| Afirmación | Los autores sostienen que retienen a Santa |
| Supuesta evidencia | Una fotografía presentada como prueba de vida |
| Pista técnica | Referencia a un cifrado de nueve letras utilizado repetidamente |
| Estado de autenticación | Ninguna afirmación sobre la retención fue verificada de manera independiente |

Comparé autónomamente el escenario con una extorsión basada en ransomware. La analogía es útil, pero en este laboratorio no se observó un ejecutable de ransomware ni evidencia de infección de un sistema. Se analizó un archivo transformado y una nota, no un caso de ransomware real.

**Hipótesis inicial:** la doble extensión y la referencia a nueve letras podrían corresponder a una clave de nueve caracteres reutilizada. Esta interpretación debía validarse; el enunciado por sí solo no especificaba de manera inequívoca el algoritmo.

## 5. Análisis hexadecimal e identificación del formato

El archivo de interés conserva la extensión original aparente PNG seguida de una extensión personalizada CARBON. Esto es compatible con una convención de renombrado del escenario, pero no identifica la transformación por sí mismo.

Se examinaron los bytes iniciales:

```powershell
Format-Hex .\prueba_de_vida.png.carbon | Select-Object -First 4
```

La cabecera observada no coincidió con la firma habitual de un archivo PNG:

```text
89 50 4E 47 0D 0A 1A 0A
```

El formato PNG ofrece información estructural predecible. Además de la firma de ocho bytes, el primer bloque IHDR tiene una longitud fija de 13 bytes, representada en orden big-endian; su primer byte de longitud es cero. Esto permitió disponer de nueve bytes de texto conocido para contrastar la pista de una posible clave de nueve caracteres.

La diferencia de cabeceras es un hallazgo objetivo. No demuestra por sí sola que el archivo esté cifrado en lugar de dañado, comprimido o transformado de otro modo.

![Inspección hexadecimal inicial del archivo transformado.](capturas/Dia-14-03.webp)

*Inspección hexadecimal inicial del archivo transformado.*

## 6. Análisis criptográfico de texto conocido

Se planteó probar XOR con clave repetitiva. La operación XOR es reversible con la misma clave:

```text
C = P XOR K
P = C XOR K
K = C XOR P
```

Donde C representa el byte cifrado, P el byte original esperado y K el byte correspondiente de la clave.

En una transformación XOR repetitiva, conocer suficientes bytes originales en posiciones conocidas permite plantear una clave candidata de la longitud considerada. Se confrontaron nueve bytes iniciales del archivo con los nueve bytes esperados de una cabecera PNG estándar.

Las dos primeras operaciones produjeron caracteres legibles y coherentes. Confirmé el resultado inicial y completé la deducción de la clave mediante un pequeño bucle de PowerShell. La clave obtenida tenía nueve letras, en consonancia con la pista narrativa.

La legibilidad de la clave candidata constituye una señal favorable, no una prueba concluyente. La validación decisiva fue aplicar la hipótesis a la imagen completa y comprobar su formato y contenido.

### Concepto clave

El uso repetitivo de una clave XOR corta permite que estructura predecible del archivo revele información de la clave. La recuperación de este caso no implica que todos los cifrados empleados por ransomware puedan romperse de la misma forma ni que XOR carezca de usos legítimos dentro de otros diseños criptográficos.

La clave concreta, las secuencias completas de entrada del reto y el script de recuperación íntegro se omiten intencionadamente en el write-up para evitar publicar una solución completa sin autorización.

## 7. Recuperación y validación del archivo

Se implementó una transformación local en PowerShell con el siguiente flujo:

1. Lectura de los bytes del archivo original.
2. Conversión de la clave candidata a bytes.
3. Aplicación de XOR al contenido con la clave repetitiva.
4. Escritura de los datos en un archivo derivado independiente.
5. Verificación de la firma y de componentes de la estructura PNG.

Tras la reconstrucción, se volvió a inspeccionar la cabecera:

```powershell
Format-Hex .\prueba_recuperada.png | Select-Object -First 3
```

| Comprobación | Resultado observado |
|---|---|
| Firma PNG | Coincide con la firma estándar |
| Bloque IHDR | Identificado, con longitud inicial coherente |
| Bloque IDAT | Identificado |
| Anchura | 960 píxeles |
| Altura | 540 píxeles |
| Visualización | El archivo recuperado se mostró como una imagen legible |
| Archivo original | Se utilizó como entrada y no como destino de escritura |

Se registró el SHA-256 de la nueva evidencia:

```powershell
Get-FileHash .\prueba_recuperada.png -Algorithm SHA256
```

**SHA-256 de prueba_recuperada.png (registrado durante la investigación):**

```text
CCB5A8826B02FDD579CA8567F91BA6F731721B24A8A461A4722834DD7FCF66ED
```

La firma, la estructura inicial y la visualización coherente apoyan la recuperación correcta. No se realizó una comprobación independiente de todos los bloques y CRC del PNG ni una comparación contra un original en texto claro de procedencia confiable.

## 8. Evaluación de la evidencia visual

La imagen recuperada mostraba una representación gráfica y texto que se presentaba como una prueba de vida. Contenía posibles pistas narrativas adicionales para la investigación.

Había advertido desde un principio que no se sabía si los autores realmente retenían a Santa. El análisis permitió recuperar el contenido oculto, no autenticar lo representado.

| Concepto | Interpretación en este caso |
|---|---|
| Confidencialidad | La transformación ocultaba los datos de la imagen y pudo revertirse en el laboratorio |
| Integridad | Los hashes registrados son referencias para detectar cambios en los respectivos archivos |
| Autenticidad | No se estableció quién creó la imagen, cuándo ni si representa hechos reales |
| Credibilidad de la amenaza | La nota y la imagen son afirmaciones que requieren corroboración independiente |

Confirmé que la flag fue aceptada por la plataforma. La flag y la pieza narrativa 14/24, junto con el contenido específico de la imagen que podría funcionar como pista posterior, quedan en el registro privado.

## 9. Aplicación en el mundo real: respuesta defensiva ante extorsión

En una investigación real de ransomware o extorsión, una nota de rescate, una extensión de archivo personalizada y cambios de firmas pueden ser indicadores de interés, pero requieren correlación con evidencia adicional.

| Fase | Acción recomendada |
|---|---|
| Detección | Monitorizar modificaciones masivas de archivos, cambios inusuales de extensión, notas de rescate y actividad anómala de procesos |
| Preservación | Conservar las notas y archivos afectados, registrar hashes, marcas de tiempo y metadatos antes de realizar transformaciones |
| Investigación | Identificar la familia o el método de transformación a partir de evidencia, no solo de la extensión |
| Contención | Si se confirma una infección real, coordinar el aislamiento de equipos afectados según el procedimiento de respuesta a incidentes |
| Recuperación | Trabajar sobre copias y evaluar respaldos íntegros y métodos de recuperación verificados y autorizados |
| Validación | Verificar los archivos recuperados, documentar los resultados y corroborar de forma independiente cualquier afirmación extorsiva |

No se ejecutó código de ransomware, no se contactó infraestructura externa y no se efectuó ningún pago en el escenario del reto. Las consideraciones anteriores son recomendaciones generales, no acciones realizadas sobre infraestructura productiva.

## 10. Registro de aprendizaje y áreas de mejora

| Competencia | Desempeño observado | Refuerzo recomendado |
|---|---|---|
| Preservación de evidencias | Calculó los hashes iniciales y el hash de la imagen derivada | Repetir hashes al cierre y documentar cadena de custodia |
| Identificación de extorsión | Relacionó autónomamente el escenario con ransomware y extorsión | Diferenciar escenario de rescate de infección técnica confirmada |
| Evaluación de credibilidad | Cuestionó por cuenta propia la afirmación de que retenían a Santa | Buscar fuentes independientes de autenticación |
| Identificación de archivos | Detectó la doble extensión y la firma incongruente | Practicar identificación por firmas y validación de estructuras |
| Razonamiento criptográfico | Identificó la importancia de la pista de nueve letras; precisó guía para iniciar el método | Reforzar XOR simétrico, claves repetitivas y análisis de texto conocido |
| Automatización de recuperación | Aplicó las operaciones de lectura y transformación en PowerShell con guía | Practicar arrays de bytes, módulo, bucles y escritura de derivados |
| Validación posterior | Verificó firma, bloques, visualización y calculó SHA-256 del derivado | Incorporar validación estructural integral y comparación con referencia confiable |

**Progreso respecto a los retos anteriores:** registré hashes tanto en la fase inicial como en la recuperación, apliqué el conocimiento previo de firmas de archivo y mostré pensamiento crítico al cuestionar la autenticidad de la prueba de vida desde el inicio.

## 11. Limitaciones y conclusión

Este informe se fundamenta en las capturas del análisis hexadecimal, hashes, nota de rescate, imagen recuperada y confirmación del investigador. No se recibieron los archivos originales para verificar independientemente sus hashes o reproducir el resultado. El nombre de la categoría de análisis es descriptivo; no se verificó la categoría oficial, dificultad ni autor. No se estableció la autenticidad o procedencia de la imagen, la identidad de la persona representada ni la existencia de un incidente de ransomware real.

El reto fue resuelto mediante análisis de texto conocido y reversión de una transformación XOR con una clave repetitiva corta. La validación de la estructura PNG, su visualización y la confirmación de la flag permitieron completar el escenario CTF.

El ejercicio demuestra competencias aplicables a análisis forense y respuesta a incidentes: preservación de evidencias, interpretación de señales técnicas, validación de hipótesis criptográficas, recuperación de información y evaluación crítica de afirmaciones adversarias.

**Nota de publicación:** este write-up está orientado al registro personal y al eventual portafolio profesional. Revisar las normas del evento antes de publicar. No incluir la clave concreta, flag, pieza narrativa, imagen recuperada ni solución completa sin autorización.

---

## Nota sobre evidencias omitidas

Se omite prueba_recuperada.png: la imagen descifrada muestra la flag en texto.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
