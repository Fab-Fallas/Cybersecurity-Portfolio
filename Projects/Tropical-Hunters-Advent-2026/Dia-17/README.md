# Día 17 — La nariz de Rodolfo

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 17/24 |
| Categoría | Reverse Engineering (ELF) / RC4 modificado |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: ingeniería inversa estática de un ejecutable ELF y recuperación de una bitácora cifrada en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Categoría de análisis | Ingeniería inversa / criptografía aplicada |
| Dificultad y autor oficial del reto | No verificados |
| Evidencias originales | `baliza` y `bitacora.log.enc` |
| Entorno | Windows, PowerShell, Python, Ghidra 12.2 y JDK 25 |
| Resultado histórico | Resuelto; flag aceptada según confirmación del investigador |

## 1. Resumen ejecutivo

Se investigó el ejecutable de una baliza que almacenaba una bitácora cifrada en el escenario Tropical Hunters. El enunciado indicaba que el algoritmo era similar a un cifrado conocido, pero incorporaba una modificación que impedía utilizar directamente una implementación convencional.

Tras registrar los hashes iniciales, se identificó el binario como un ELF de 64 bits para arquitectura x86-64. Una primera extracción de cadenas reveló un mensaje relacionado con el resultado del cifrado. Se utilizó dicha cadena como punto de partida para localizar una referencia cruzada y la función principal mediante Ghidra.

El análisis del pseudocódigo identificó una clave de 20 bytes incorporada en el binario y una rutina compatible con RC4, cuya generación del flujo de bytes incluía una modificación en el cálculo de uno de sus índices.

Se reprodujo únicamente la transformación de datos en un script local de Python, sin ejecutar el ejecutable original. El procesamiento recuperó una bitácora legible de 286 bytes, se registró su SHA-256 y el investigador confirmó que la flag fue aceptada por la plataforma.

Este reto constituyó mi primera experiencia práctica utilizando Ghidra y permitió introducir herramientas y conceptos de ingeniería inversa relevantes para el análisis defensivo.

## 2. Objetivos

- Preservar referencias de integridad de las evidencias originales.
- Identificar el formato, arquitectura y características principales del ejecutable.
- Extraer cadenas e identificar indicadores relevantes sin ejecutar el programa.
- Familiarizarse con Ghidra, sus vistas y el análisis estático.
- Localizar funciones mediante referencias cruzadas.
- Comprender los parámetros y el comportamiento de una función descompilada.
- Identificar una implementación criptográfica modificada y sus debilidades.
- Recuperar y validar datos de manera local, conservando una evidencia derivada independiente.

## 3. Preservación e inventario de evidencias

Antes de analizar el contenido de los archivos se calculó su SHA-256:

```powershell
Get-FileHash .\baliza, .\bitacora.log.enc -Algorithm SHA256
```

| Evidencia | Estado y finalidad |
|---|---|
| `baliza` | Ejecutable original suministrado por el reto; analizado estáticamente |
| `bitacora.log.enc` | Archivo cifrado original; se utilizó como entrada de solo lectura |
| `TropicalHunters_Day17` | Proyecto privado de Ghidra para la importación y análisis |
| `recuperar_baliza.py` | Script independiente que reproduce la transformación de datos |
| `bitacora_recuperada.log` | Evidencia derivada, 286 bytes de texto recuperado |
| Capturas de Ghidra y PowerShell | Registro de identificación, análisis, hashes y resultado |

**SHA-256 de baliza:**

```text
2EB22373D00D772A7A10EDD1E8A31BF30C44C2443E51245A0A988AA1D8D3DBB9
```

**SHA-256 de bitacora.log.enc:**

```text
8A07F4B7D1661FEDD95F170B464C2CCA60EB7171AE176CEEEDF1AFCC0533933F
```

Los valores proceden de capturas de PowerShell. El SHA-256 de baliza también apareció en el resumen de importación de Ghidra y coincidía con el registrado anteriormente. Esto corrobora la identidad del binario importado respecto de la referencia inicial observada, sin constituir por sí solo una cadena de custodia completa.

No se dispone de hashes oficiales de referencia ni se volvieron a medir ambos originales al finalizar. Los archivos no fueron recibidos para verificación independiente.

![Registro de huellas y cabeceras de los artefactos analizados estáticamente.](capturas/Dia-17-02.webp)

*Registro de huellas y cabeceras de los artefactos analizados estáticamente.*

## 4. Análisis inicial del formato y de las cadenas

Se inspeccionaron los primeros bytes de ambos archivos:

```powershell
Format-Hex .\baliza | Select-Object -First 4
Format-Hex .\bitacora.log.enc | Select-Object -First 4
```

La cabecera de baliza comienza con:

```text
7F 45 4C 46 02 01 01
```

| Campo | Interpretación |
|---|---|
| 7F 45 4C 46 | Firma ELF (Executable and Linkable Format) |
| 02 | Clase ELF de 64 bits |
| 01 | Little Endian |
| Arquitectura declarada en la cabecera | x86-64 |
| Tipo de archivo | Ejecutable ELF |

La cabecera del archivo bitacora.log.enc no presentó una firma conocida a simple vista. Esto es compatible con datos cifrados, pero su apariencia no demuestra por sí sola cuál fue el algoritmo ni si el contenido tiene una determinada entropía.

Se realizó una extracción estática de cadenas ASCII utilizando Python, seleccionando términos relacionados con criptografía, nombres de archivos, mensajes de uso y la baliza. La cadena más relevante fue:

```text
baliza: %ld bytes cifrados
```

También aparecieron mensajes genéricos relativos a errores de claves, pero no se atribuyeron automáticamente al algoritmo principal; podrían pertenecer a componentes incorporados del ejecutable.

**Hipótesis inicial:** el mensaje de salida podía servir como referencia para localizar la lógica principal y, desde ella, la transformación criptográfica de interés.

![Inspección estática de cadenas de texto en el ejecutable.](capturas/Dia-17-03.webp)

*Inspección estática de cadenas de texto en el ejecutable.*

## 5. Primer análisis estático con Ghidra

Se instaló y utilizó Ghidra 12.2 con JDK 25. No tenía experiencia previa con esta herramienta, por lo que el procedimiento se realizó de manera guiada.

### Flujo de trabajo

1. Creación de un proyecto local no compartido.
2. Importación del ejecutable original como ELF, sin iniciarlo.
3. Verificación del formato y arquitectura reconocidos.
4. Apertura del CodeBrowser.
5. Ejecución del análisis automático con las opciones predeterminadas.
6. Búsqueda de cadenas definidas y análisis de referencias cruzadas.

| Campo de importación | Hallazgo |
|---|---|
| Formato | ELF |
| Language ID | x86:LE:64:default |
| Compiler ID | gcc, configuración de análisis seleccionada |
| Comentarios del ELF | Clang 22.1.8 y LLD 22.1.8 |
| Base de imagen | 0x01000000 |
| Bloques de memoria | 11 |
| Ghidra | 12.2 |

El Compiler ID utilizado por Ghidra indica la especificación de análisis seleccionada, no demuestra que GCC fuera el compilador real. Los comentarios del ELF hacen referencia a Clang y LLD, aunque estos metadatos tampoco autentican por sí mismos su procedencia.

El análisis distinguió tres vistas principales:

| Vista | Finalidad |
|---|---|
| Symbol Tree / Program Trees | Navegación de funciones, símbolos y secciones |
| Listing | Instrucciones de máquina desensambladas y datos |
| Decompiler | Pseudocódigo reconstruido, semejante a C |

El pseudocódigo no es necesariamente idéntico al código fuente original. Los nombres automáticos de funciones y variables son hipótesis de representación y deben interpretarse mediante su uso.

## 6. Referencias cruzadas y localización de la rutina criptográfica

Mediante la ventana Defined Strings se localizó la cadena de salida del programa en la dirección 0x0100023E. Ghidra identificó una referencia cruzada en 0x01013A08.

| Elemento | Dirección observada |
|---|---|
| Cadena de salida | 0x0100023E |
| Referencia XREF | 0x01013A08 |
| Función que contiene la referencia | 0x01013870 |
| Rutina candidata de cifrado | 0x01013A30 |

Las direcciones corresponden a la imagen importada en Ghidra, no a posiciones necesariamente equivalentes dentro del archivo original.

Se examinó la función 0x01013870, cuyo pseudocódigo mostraba una comprobación de tres argumentos, apertura del archivo de entrada, obtención de su longitud, reserva de dos búferes, lectura de datos y escritura de un archivo de salida. La referencia al mensaje de bytes cifrados aparecía después de dicha escritura.

El comportamiento es compatible con una función principal de una utilidad de cifrado. Se identificó una llamada a la rutina 0x01013A30 que recibía una cadena de caracteres incorporada, su longitud de 0x14 (20 en decimal), dos búferes y la longitud de los datos.

| Parámetro inferido | Función |
|---|---|
| Puntero a una cadena incorporada | Clave candidata |
| 0x14 | Longitud de la clave en bytes |
| Puntero de entrada | Datos que se desean transformar |
| Puntero de salida | Búfer que recibe el resultado |
| Longitud de datos | Cantidad de bytes procesados |

La cadena tenía 20 caracteres ASCII, coherentes con la longitud especificada. La hipótesis de que fuera la clave se confirmó posteriormente mediante la recuperación del contenido legible. No se reproduce su valor en este informe.

## 7. Análisis del algoritmo: variante de RC4

La función 0x01013A30 presentó una estructura compatible con un cifrado de flujo basado en RC4.

### Inicialización y KSA

El pseudocódigo mostró dos bucles de 256 iteraciones. El primero inicializaba los valores de estado del 0 al 255. El segundo mezclaba la tabla utilizando bytes de la clave, índices y operaciones de intercambio.

Estas características son compatibles con el Key Scheduling Algorithm (KSA) de RC4. Aunque Ghidra representa el área de pila como un arreglo de 264 bytes, la lógica de estado observada utiliza los primeros 256.

### PRGA y modificación observada

Luego se reinicializaban dos índices y se ejecutaba un bucle por cada byte de entrada. El flujo generado se combinaba con los datos mediante XOR.

El algoritmo de generación de flujo (PRGA) era similar al de RC4, excepto por una suma adicional en la actualización de uno de los índices:

| Operación | RC4 convencional | Variante observada |
|---|---|---|
| Actualización del índice i | i = (i + 1) mod 256 | i = (i + 1) mod 256 |
| Actualización del índice j | j = (j + S[i]) mod 256 | Incluye adicionalmente el valor actualizado de i |
| Intercambio de elementos | Intercambia S[i] y S[j] | Mismo patrón observado |
| Transformación de datos | XOR con el flujo generado | XOR con el flujo generado por la variante |

El operador & 0xff mantiene los ocho bits inferiores de las sumas, equivalente al módulo 256 para estos valores no negativos. La modificación del índice cambia la secuencia generada y explica por qué una reproducción que asumiera RC4 convencional no coincidiría con lo observado.

Las referencias al desplazamiento FS y la verificación final de un valor de pila son compatibles con mecanismos de protección del compilador; no se confundieron con la clave o la transformación criptográfica.

**Hallazgo defensivo:** la clave está incorporada en el ejecutable y la implementación utiliza un algoritmo de flujo personalizado. La modificación no constituye evidencia de mejora criptográfica respecto de un diseño convencional.

## 8. Recuperación de la bitácora y validación

Se creó un script independiente en Python para reproducir solamente la operación de datos observada:

1. Lectura binaria del archivo cifrado.
2. Inicialización y mezcla del estado con la clave identificada.
3. Reproducción de la variante PRGA conforme al pseudocódigo.
4. Aplicación de XOR sobre los bytes de entrada.
5. Guardado del resultado en un archivo independiente mediante creación exclusiva, evitando sobrescribir un archivo existente.
6. Cálculo del SHA-256 del derivado y conversión a texto UTF-8.

No se ejecutó baliza ni se inició un depurador. El código de recuperación no reproduce comportamiento de conectividad ni acciones sobre la infraestructura del taller. Únicamente procesa el archivo local de laboratorio.

| Validación | Resultado |
|---|---|
| Datos recuperados | 286 bytes |
| Formato interpretado | Texto UTF-8 legible |
| Contenido | Bitácora coherente con la narrativa de la baliza |
| Flag | Aceptada según confirmación del investigador |
| Pieza narrativa | Conservada en el registro privado |

**SHA-256 de bitacora_recuperada.log:**

```text
5538A11A4282A9E3DFA2753C25FC2E24060ADCB10565F61802A6C2849E7C13AC
```

La recuperación de una bitácora coherente y la aceptación de la flag respaldan la interpretación del algoritmo y la clave. Sin un texto original de referencia o mecanismo de autenticación, no se puede demostrar la autenticidad de toda la bitácora ni su procedencia real.

El resultado contenía datos de posición incompletos y una dirección de desplazamiento. Es información narrativa del escenario; no acredita una ubicación real o exacta.

El script completo, la clave, la flag, las coordenadas y la pieza 17/24 se mantienen reservados.

## 9. Aplicación en el mundo real: análisis defensivo y criptografía

Este flujo de trabajo resulta útil para examinar aplicaciones desconocidas o muestras sospechosas en un entorno de análisis autorizado sin recurrir inicialmente a su ejecución.

| Riesgo observado | Recomendación defensiva |
|---|---|
| Clave incorporada directamente en un binario | Evitar secretos hardcoded; utilizar mecanismos adecuados de aprovisionamiento, almacenamiento y rotación |
| Uso de un cifrado legado o una variante personalizada | Emplear algoritmos y protocolos estandarizados, con bibliotecas mantenidas y revisión especializada |
| Ausencia de autenticación observada en la rutina | Adoptar cifrado autenticado cuando corresponda y validar integridad criptográfica de los datos |
| Dependencia de que el algoritmo permanezca oculto | Evaluar seguridad bajo el supuesto de que un adversario puede analizar el binario |
| Evidencia desconocida | Priorizar análisis estático y entornos aislados; documentar antes de considerar análisis dinámico |
| Posible exposición de datos de sistemas de telemetría | Identificar información sensible, revisar administración de claves y evaluar el alcance de una exposición confirmada |

Las recomendaciones son generales y no se ejecutaron sobre sistemas reales. El reto no demuestra que se haya producido una infección de malware ni una vulneración de infraestructura.

## 10. Registro de aprendizaje y áreas de mejora

Señalé explícitamente que la ingeniería inversa era completamente nueva para él. Este reto se considera una primera experiencia formativa guiada, no una demostración de dominio autónomo de la disciplina.

| Competencia | Desempeño observado | Próximo objetivo de aprendizaje |
|---|---|---|
| Preservación de evidencias | Registró hashes iniciales y del derivado | Automatizar inventario y comparar hashes al cierre |
| Identificación de ejecutables | Reconoció de forma guiada la estructura ELF | Distinguir firmas ELF, PE y otros formatos |
| Configuración de Ghidra | Primera instalación, importación y análisis guiados | Crear y gestionar proyectos sin asistencia |
| Desensamblado y descompilación | Localizó las vistas y examinó pseudocódigo | Separar instrucciones de máquina de interpretaciones del descompilador |
| Referencias cruzadas (XREF) | Localizó una cadena y siguió su referencia | Practicar navegación entre funciones, datos y llamadas |
| Interpretación de funciones | Identificó parámetros y pseudocódigo con apoyo | Renombrar variables por su función comprobada y documentar hipótesis |
| Reconocimiento criptográfico | Identificó KSA y PRGA mediante orientación | Comparar patrones de algoritmos y distinguir modificaciones |
| Recuperación de información | Reprodujo la variante en Python mediante un script guiado | Construir transformaciones pequeñas y comprobar cada etapa |

**Progreso principal:** por primera vez se pasó de un ejecutable sin código fuente a una interpretación estructurada de su comportamiento, usando cadenas, referencias, pseudocódigo y validación sobre evidencia.

### Ruta sugerida de práctica

1. Repetir el flujo de importación y navegación con un ejecutable de laboratorio.
2. Practicar lectura de funciones sencillas en C y sus pseudocódigos descompilados.
3. Identificar argumentos, búferes, bucles, condiciones y operaciones bit a bit.
4. Localizar cadenas y seguir XREF hasta una función de interés.
5. Contrastar una hipótesis mediante un ejemplo de datos controlados y una implementación independiente.

## 11. Limitaciones y conclusión

El informe se fundamenta en las capturas compartidas de PowerShell y Ghidra, los fragmentos de pseudocódigo registrados durante la sesión y su confirmación escrita de la aceptación de la flag. No se recibieron los archivos originales y derivados para reproducir de manera independiente el análisis o verificar sus hashes. No se realizó un análisis exhaustivo de todas las funciones del binario ni un análisis dinámico del ejecutable. No se verificaron la dificultad, categoría oficial o autor del reto; la clasificación utilizada es descriptiva.

La hipótesis criptográfica fue consistente con las características de la rutina descompilada y se validó al recuperar texto legible en el equipo de análisis. La evidencia original se analizó estáticamente; la recuperación se realizó mediante un programa separado.

El reto incorporó Ghidra al conjunto de herramientas utilizadas y permitió practicar una metodología defensiva de ingeniería inversa basada en identificación, navegación de referencias, interpretación de funciones, reconstrucción de comportamiento y validación de resultados.

**Nota de publicación:** este write-up está orientado al registro de aprendizaje y eventual portafolio profesional. Revisar las normas del evento antes de publicarlo. Conservar la clave, flag, pieza narrativa, bitácora recuperada y solución completa en un registro privado.

---

## Nota sobre evidencias omitidas

Se omite bitacora_recuperada.log: el texto descifrado contiene la flag.

**Material privado:** El script específico de recuperación se mantiene en el archivo privado porque contiene material de clave del reto.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
