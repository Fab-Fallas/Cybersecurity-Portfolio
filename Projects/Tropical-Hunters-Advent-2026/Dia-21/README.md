# Día 21 — La máquina de carbón

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 21/24 |
| Categoría | Pwn / Heap Overflow |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Informe técnico de seguridad defensiva (Blue Team). Análisis estático de un ejecutable ELF, identificación de una deficiencia de seguridad de memoria y evaluación del impacto observado.

| Campo | Detalle |
|---|---|
| Fecha | 22 de diciembre de 2026 |
| Autor del reto | nightwing |
| Entorno | CTF autorizado; Windows PowerShell 5.1, Ghidra 12.2 y cliente TCP |
| Resultado histórico | Resuelto; flag recuperada en la captura de terminal y aceptada por la plataforma según confirmación del investigador |
| Enfoque | Exclusivamente defensivo; sin instrucciones, código, datos de prueba ofensivos ni secretos del reto |

## 1. Resumen ejecutivo

Se analizó un ejecutable distribuido por los organizadores del CTF que simulaba el funcionamiento de una máquina de carbón. El objetivo defensivo consistió en identificar cómo gestionaba la entrada del usuario, determinar si existían controles de memoria suficientes y caracterizar las consecuencias de una escritura que excediera los límites de su campo de almacenamiento.

El análisis de la cabecera del archivo y la descompilación permitieron identificar un ejecutable ELF de 64 bits para arquitectura x86-64. Se observó una discrepancia entre la capacidad de un campo de datos en memoria dinámica y el límite que el programa establece para su lectura. Esta condición permite comprometer la integridad de los datos contiguos dentro del mismo objeto, incluidos datos internos que determinan el flujo de ejecución.

La comprobación final realizada por el investigador produjo el mensaje de finalización previsto por el laboratorio y el contenido esperado. Confirmé posteriormente que la plataforma aceptó la flag. Este resultado es coherente con el riesgo identificado mediante ingeniería inversa. El informe no reproduce procedimientos de modificación del flujo de ejecución ni resultados secretos.

## 2. Objetivos y alcance

- Preservar el archivo original y registrar su huella SHA-256.
- Identificar el formato, la arquitectura y el orden de bytes.
- Examinar el manejo de memoria y de entradas mediante análisis estático.
- Diferenciar la capacidad de un campo de la capacidad de la asignación que lo contiene.
- Clasificar el hallazgo, valorar su impacto y proponer controles preventivos y detectivos.
- Documentar las observaciones sin publicar instrucciones operativas ofensivas.

El alcance se limitó al binario y al servicio expresamente proporcionados para el reto. No se evaluaron aplicaciones productivas, otros usuarios, otros puertos ni sistemas ajenos al laboratorio.

## 3. Preservación e inventario de evidencias

| Propiedad | Valor observado |
|---|---|
| Archivo original | `maquina-de-carbon` |
| Tamaño en disco | 359 600 bytes |
| SHA-256 inicial | `29B15CDD6B27BDC59CA3A2C18BF3F7DB1E671180B13EA3C6D96F1EFF0B8CAB3F` |
| Firma del archivo | `7F 45 4C 46` |
| Formato | ELF ejecutable |
| Clase | ELF64 |
| Orden de bytes | Little Endian |
| Arquitectura | AMD64 / x86-64 |
| Origen | Archivo facilitado en el reto |

La huella inicial se transcribió de la captura de PowerShell registrada durante la sesión. No se recibió una huella posterior del archivo ni el binario para recalcularla de forma independiente. Por tanto, el registro inicial está disponible, pero la integridad comparativa final queda pendiente.

### Inventario de evidencia

| ID | Evidencia | Resultado |
|---|---|---|
| E-01 | Enunciado y descripción del laboratorio | Hipótesis de deficiencia en el manejo de entradas |
| E-02 | Huella, tamaño y cabecera hexadecimal | Identificación inicial del artefacto |
| E-03 | Resumen de importación de Ghidra | Arquitectura y formato reconocidos |
| E-04 | Descompilación de la función principal | Gestión de memoria y discrepancia de límites |
| E-05 | Descompilación de la rutina personalizada de lectura | Semántica de lectura y condiciones de finalización |
| E-06 | Descompilación de la lógica de respuesta alternativa | Identificación de comportamiento sensible |
| E-07 | Captura de conectividad y mensaje inicial | Servicio accesible en el entorno autorizado |
| E-08 | Captura de terminal del resultado final | Mensaje de finalización y contenido esperado observados |
| E-09 | Confirmación del investigador | Flag aceptada por la plataforma; no se aportó captura de la aceptación |

Las capturas constituyen la fuente de las observaciones. No se incluyen direcciones de memoria, datos de entrada usados en la comprobación final, credenciales, flags ni piezas narrativas. No se adjuntan imágenes originales para evitar divulgar información del laboratorio y datos de la estación del investigador.

![Registro de tamaño, SHA-256 y cabecera ELF del ejecutable.](capturas/Dia-21-03.webp)

*Registro de tamaño, SHA-256 y cabecera ELF del ejecutable.*

## 4. Identificación del ejecutable

El encabezado ELF contiene la información necesaria para distinguir su formato, clase y arquitectura. La interpretación durante la sesión fue confirmada por Ghidra:

| Campo de la cabecera | Valor | Interpretación |
|---|---|---|
| Magic | `7F 45 4C 46` | Formato ELF |
| EI_CLASS | `02` | Clase de 64 bits |
| EI_DATA | `01` | Little Endian |
| e_type | `02 00` | Ejecutable ELF |
| e_machine | `3E 00` | Arquitectura x86-64 |

El resumen de importación mostró el lenguaje de Ghidra x86:LE:64, identificación de compilador GCC, 814 funciones y 1660 símbolos registrados en esa etapa. También incluyó referencias a archivos fuente de C. Estas propiedades dan contexto al análisis, pero la identificación del compilador no acredita la versión exacta de la cadena de compilación.

El número de bytes administrados por Ghidra no debe equipararse necesariamente al tamaño del archivo en disco, pues el modelo de memoria del programa puede incluir regiones y metadatos adicionales.

## 5. Análisis estático

### 5.1. Método

Se creó un proyecto independiente en Ghidra, se importó el ejecutable y se verificó su arquitectura. Inicialmente, el listado mostraba bytes sin desensamblar y no se obtenía pseudocódigo. El análisis automático permitió reconocer instrucciones y examinar las funciones relevantes.

Se inspeccionaron la función principal, la rutina que lee la entrada estándar y la lógica de salida. El pseudocódigo es una reconstrucción de Ghidra y no una copia del código fuente original.

### 5.2. Gestión de memoria

La función principal reserva memoria dinámica mediante `malloc()`. En el objeto se almacenan tanto datos suministrados por el usuario como información interna de control. El límite de lectura se deriva de una capacidad más amplia que la del campo de datos de destino.

La causa observable es una validación insuficiente de los límites del campo. Incluso cuando la operación permanece dentro de la asignación total, puede alterar información perteneciente a otro miembro del objeto.

Esta distinción es importante: no hay evidencia de que se haya escrito fuera de toda la asignación del heap ni de que se hayan corrompido metadatos del asignador.

### 5.3. Comportamiento de la rutina de lectura

La rutina utiliza una lectura desde la entrada estándar, con un contador acumulativo. Una llamada puede recibir varios bytes; no necesariamente procesa un único byte por iteración. El contador permite avanzar la ubicación de escritura y conservar los datos anteriores.

La rutina termina cuando se cumple el límite solicitado o cuando la lectura retorna un resultado no positivo. Puede permanecer esperando datos si el flujo continúa abierto. No se identificó un bucle infinito intrínseco a partir de esa condición.

La función confía en la longitud proporcionada por quien la invoca y no dispone de una comprobación independiente de la capacidad del campo. Asimismo, la interfaz observada no comunica explícitamente al llamador si la lectura fue completa o parcial.

## 6. Correlación de evidencias y resultado observado

Se verificó la accesibilidad del servicio TCP autorizado y se obtuvo su mensaje de bienvenida. Durante la investigación se observó también un cierre de conexión. Ese hecho aislado no permite concluir que existió una excepción de memoria, pues no se dispone del estado de salida del proceso ni de registros del servidor.

En una fase posterior, aporté una captura de mi terminal en la que se observa el mensaje final previsto por el reto y la recuperación del contenido de validación. La evidencia es coherente con el comportamiento de la rutina de salida identificada en el análisis estático.

El informe distingue las observaciones directas de las inferencias. El resultado final acredita que se alcanzó la respuesta esperada del laboratorio, pero no constituye por sí mismo una traza de memoria ni una demostración de ejecución arbitraria de código, acceso al sistema operativo o interrupción de un servicio real. Confirmé expresamente la aceptación de la flag en la plataforma; no se aportó una captura de dicha aceptación.

## 7. Registro formal del hallazgo MEM-01

| Campo | Detalle |
|---|---|
| Identificador | MEM-01 |
| Título | Validación incorrecta de la longitud de escritura en un campo de memoria dinámica |
| Componente | Gestión de entrada y almacenamiento en memoria |
| Clasificación principal | CWE-805 — Buffer Access with Incorrect Length Value |
| Clasificación contextual | CWE-122 — Heap-based Buffer Overflow |
| Categoría general relacionada | CWE-787 — Out-of-bounds Write |
| Severidad | Alta, estimación cualitativa en el escenario del laboratorio |
| Resultado histórico | Deficiencia identificada por análisis estático; respuesta final observada y aceptación del reto confirmada por el investigador |
| Prioridad de corrección | Alta |

Las clasificaciones describen un único hallazgo desde diferentes niveles de abstracción y no tres vulnerabilidades independientes. CWE-805 refleja la causa: una operación de memoria emplea una longitud incorrecta respecto del búfer previsto. CWE-122 describe el contexto de memoria dinámica y CWE-787 representa la categoría general de escritura fuera del límite del búfer destinado a los datos.

### Impacto y alcance

| Dimensión | Evaluación |
|---|---|
| Confidencialidad | Divulgación del contenido previsto por el reto observada; no se demostró acceso a otros archivos ni datos |
| Integridad | Riesgo de corrupción de campos internos y pérdida de integridad del flujo de ejecución |
| Disponibilidad | Un cierre de conexión fue reportado; la causa no fue verificada |
| Alcance | Instancia autorizada del laboratorio |
| Escalada de privilegios del sistema operativo | No demostrada |
| Ejecución arbitraria | No demostrada |

No se asigna una puntuación CVSS numérica, pues no se evaluaron todas las condiciones operativas, privilegios del proceso ni límites de impacto de una aplicación real.

## 8. Recomendaciones de prevención

| Prioridad | Control | Aplicación recomendada |
|---|---|---|
| Alta | Validación de límites | Establecer la longitud máxima a partir de la capacidad del campo concreto, no del objeto contenedor |
| Alta | Separación de datos y control | Evitar almacenar datos de usuario junto a información modificable que determine el flujo de ejecución |
| Alta | Control de errores | Comprobar las asignaciones de memoria, los resultados de lectura y las lecturas incompletas |
| Alta | Gestión de texto | Reservar espacio para la terminación nula cuando se requiera una cadena C y medir longitudes en bytes |
| Alta | Privilegio mínimo | Restringir los permisos del proceso y separar los recursos sensibles de las funciones de entrada |
| Media | Endurecimiento de compilación | Revisar la disponibilidad de ASLR, PIE, NX, protección de pila y mecanismos de integridad de flujo de control |
| Media | Desarrollo seguro | Habilitar advertencias del compilador, análisis estático, sanitizadores y revisión de código |
| Media | Pruebas de regresión | Verificar límites, lecturas parciales, errores de entrada y consistencia de datos internos |
| Media | Aislamiento | Ejecutar componentes nativos en entornos limitados, con recursos y tiempos de espera adecuados |

Las mitigaciones de plataforma complementan la corrección de la causa raíz, pero no sustituyen una gestión adecuada de los límites. La protección de pila, por ejemplo, no garantiza la detección de corrupciones entre campos de un objeto situado en el heap. Del mismo modo, los sanitizadores generales pueden no detectar todos los desbordamientos internos de objetos; deben complementarse con comprobaciones explícitas y pruebas de invariantes.

## 9. Detección y respuesta Blue Team

### Telemetría recomendada

- Registrar longitudes de entrada rechazadas y fallos de validación, evitando conservar datos sensibles.
- Supervisar excepciones de memoria, cierres anómalos, terminaciones inesperadas y reinicios del servicio.
- Correlacionar eventos de aplicación con registros del proceso, métricas de disponibilidad y trazas de diagnóstico.
- Incorporar alertas de violaciones de integridad del flujo de control cuando la plataforma lo permita.
- Identificar accesos a recursos sensibles que no correspondan al flujo de operación normal.

Un evento aislado de desconexión TCP carece de suficiente contexto para atribuirlo a un incidente de memoria. Debe correlacionarse con registros de ejecución y condiciones normales de servicio.

### Matriz de validación de una corrección futura

| Caso defensivo | Resultado esperado |
|---|---|
| Entrada válida dentro del límite | Operación normal |
| Entrada en el límite permitido | Manejo correcto, incluyendo terminación si corresponde |
| Entrada excesiva o mal formada | Rechazo controlado, sin afectar campos internos |
| Lectura incompleta o cierre del cliente | Gestión explícita del error y finalización segura |
| Error de asignación | Salida controlada, sin desreferenciar punteros inválidos |
| Integridad de campos internos | Estado de control independiente de los datos externos |
| Acceso a recursos sensibles | Solo mediante flujos autorizados y verificables |
| Monitoreo | Eventos registrados sin divulgar datos privados |

Estas pruebas se proponen para una versión corregida: no se afirma que hayan sido ejecutadas.

## 10. Aprendizajes y áreas de mejora

### Conocimientos demostrados

- Identificación de archivos ELF mediante su firma sin necesidad de ejecutarlos.
- Interpretación correcta de la clase de 64 bits y del orden Little Endian.
- Uso de Ghidra para importar, analizar y descompilar un binario.
- Distinción entre memoria de pila y memoria dinámica.
- Revisión de funciones de lectura y de la capacidad real de sus destinos.
- Separación de evidencia estática, comportamiento observado e impacto inferido.

### Conceptos a reforzar

| Observación durante el ejercicio | Aprendizaje |
|---|---|
| No se reconocía inicialmente el identificador de arquitectura | Consultar el campo e_machine del ELF e interpretar su endianness |
| El descompilador no mostraba una función | Completar el análisis automático antes de interpretar pseudocódigo |
| Se confundió la lectura por bloques con la lectura byte a byte | Revisar los parámetros y valores retornados por las llamadas de lectura |
| Se interpretó una espera de entrada como bucle infinito | Distinguir la entrada bloqueante de una condición de salida defectuosa |
| Se confundió la memoria asignada con la capacidad del campo interno | Validar los límites del objeto lógico de destino |
| Un cliente de red no era reconocido por PowerShell | Diferenciar disponibilidad de una herramienta, ruta de instalación y conectividad |
| Se observó una ruta de archivo en el binario | Distinguir una cadena que referencia un archivo de su contenido real |

Completé de forma independiente la etapa final del laboratorio.

## 11. Limitaciones y conclusión

El análisis se fundamenta en las capturas aportadas y en la interpretación estática del ejecutable. No se recibió el archivo original para repetir el análisis, recalcular su huella, revisar exhaustivamente las protecciones de compilación ni obtener trazas de memoria. Tampoco se presenta una comprobación de integridad posterior o una evaluación de una versión corregida. La aceptación de la flag fue confirmada por el investigador; no se dispone de una captura adicional de la aceptación en la plataforma.

La actividad pone de manifiesto que una operación con un límite explícito puede seguir siendo insegura cuando ese límite no corresponde a la capacidad del campo de destino. El riesgo aumenta cuando los datos del usuario se almacenan junto a información que condiciona el comportamiento del programa.

Desde una perspectiva Blue Team, la prioridad es eliminar la causa de corrupción de memoria, separar datos de control y proteger los recursos sensibles. El caso aporta una evidencia valiosa para el portafolio técnico en ingeniería inversa, revisión de código nativo y seguridad de memoria.

### Referencias

- [MITRE CWE-805 — Buffer Access with Incorrect Length Value](https://cwe.mitre.org/data/definitions/805.html)
- [MITRE CWE-122 — Heap-based Buffer Overflow](https://cwe.mitre.org/data/definitions/122.html)
- [MITRE CWE-787 — Out-of-bounds Write](https://cwe.mitre.org/data/definitions/787.html)
- [SecWing Academy — Día 21: Memoria en C, la pila y sus bordes](https://secwing.academy/adviento/21)

---

*Informe elaborado para el registro de aprendizaje y el portafolio técnico de Fabián Fallas Mena. Alcance limitado a un CTF autorizado. Documento de orientación defensiva sin procedimientos de explotación ni secretos del laboratorio.*

**Material privado:** El script de explotación y el anexo operativo quedaron en el archivo privado. Esta edición conserva el análisis estático, el impacto, la detección y las recomendaciones.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
