# Día 22 — El candado del trineo

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 22/24 |
| Categoría | Reverse Engineering — Intérprete de bytecode propio |
| Dificultad | Difícil |
| Puntuación | 350 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Informe de análisis de software y seguridad defensiva | Tropical Hunters — Adviento 2026**

| Campo | Registro |
|---|---|
| Fecha | 22 de diciembre de 2026 (Costa Rica, UTC−06:00) |
| Artefacto | candado |
| Resultado histórico | Resuelto y aceptado; calendario de la plataforma muestra el día 22 como resuelto |
| Enfoque | Ingeniería inversa, verificación de comportamiento y recomendaciones Blue Team |

## 1. Resumen ejecutivo

Se analizó un ejecutable ELF proporcionado por un reto autorizado de ingeniería inversa. El programa simula un candado y contiene una rutina local de validación de entradas que emplea un intérprete de instrucciones personalizado. El análisis permitió comprender el flujo de control, identificar una tabla de saltos y reconocer operaciones aritméticas y lógicas reversibles sobre bytes.

La ausencia de nombres descriptivos de funciones y los errores de recuperación del descompilador requirieron analizar el ensamblador y completar manualmente la información de flujo dentro de Ghidra. El pseudocódigo resultante permitió validar la hipótesis inicial y construir un modelo matemático independiente que coincidió con los 16 valores de referencia.

El comportamiento esperado del reto se confirmó mediante la ejecución del programa en el entorno de análisis y la aceptación posterior de la plataforma. El resultado evidencia que la protección de un secreto no debe descansar exclusivamente en la dificultad de interpretar un ejecutable.

El informe mantiene un enfoque defensivo. No incorpora la entrada recuperada, la flag, la pieza narrativa, las constantes de referencia completas, instrucciones de recuperación del secreto ni código que las reproduzca.

## 2. Objetivos y alcance

- Identificar el formato, arquitectura y propiedades básicas del artefacto.
- Comprender la inicialización y el flujo de la aplicación cuando sus símbolos no permiten identificar fácilmente la función principal.
- Contrastar el pseudocódigo con el ensamblador y mejorar la precisión de la descompilación.
- Caracterizar el intérprete personalizado y sus decisiones de validación.
- Diferenciar ofuscación, seguridad criptográfica y autenticación.
- Proponer medidas de diseño seguro y verificación para un entorno real.

**Alcance:** exclusivamente el archivo facilitado por el reto y las capturas de trabajo de la sesión. No se realizó evaluación de sistemas de terceros, infraestructura de producción ni servicios externos. La ejecución del ejercicio no constituye un ensayo de seguridad física de un candado real.

## 3. Preservación e inventario de evidencias

| Propiedad | Valor observado |
|---|---|
| Nombre | candado |
| Tamaño inicial | 287 128 bytes |
| SHA-256 inicial (transcripción de PowerShell) | `54F911B44F901FFE34F157AC9659ED8D533074DDBE009E2E53FE8D8DFFBD9A05` |
| SHA-256 posterior | No registrado |
| Herramientas observadas | Windows PowerShell, Ghidra, Python y entorno Linux WSL |

### Registro de evidencia

| ID | Evidencia | Observación |
|---|---|---|
| E-01 | Pantalla del reto | Categoría, dificultad, objetivo y archivo ofrecido |
| E-02 | Terminal inicial | Hash, tamaño y cabecera ELF |
| E-03 | Symbol Tree y punto de entrada | Nombres de funciones generados por Ghidra; inicialización localizada |
| E-04 | Pseudocódigo de aplicación | Lectura limitada, normalización y requisito de longitud |
| E-05 | Descompilación inicial del validador | Advertencias de recuperación de tabla de saltos |
| E-06 | Listing y sección de datos | Secuencia de instrucciones, salto indirecto y cinco punteros |
| E-07 | Editor de referencias y ejecución del script de Ghidra | Corrección de metadatos del análisis; cinco destinos identificados |
| E-08 | Pseudocódigo reconstruido | Parámetro de entrada, estado de validación y ramas de la máquina virtual |
| E-09 | Capturas de datos | Cuatro grupos de 16 bytes utilizados en la validación |
| E-10 | Salida del modelo independiente | Coincidencia matemática de 16/16 posiciones |
| E-11 | Terminal Linux | Resultado esperado emitido por el ejecutable |
| E-12 | Calendario final | Día 22 marcado como resuelto; 22/24 retos completados |

Las capturas y salidas aportadas constituyen las fuentes primarias del análisis. La huella inicial permite identificar el artefacto de referencia, pero, sin una segunda huella ni acceso a los bytes originales, no se certifica la integridad posterior. Se omiten las capturas sin sanitizar para no publicar secretos del ejercicio ni datos de la estación del investigador.

![Identificación de formato ELF y registro inicial del artefacto.](capturas/Dia-22-03.webp)

*Identificación de formato ELF y registro inicial del artefacto.*

## 4. Identificación del ejecutable

| Campo ELF | Interpretación |
|---|---|
| Firma | 7F 45 4C 46: ELF |
| EI_CLASS | 02: ELF64 |
| EI_DATA | 01: little endian |
| e_machine | 0x003E: x86-64 (AMD64) |
| e_type | 0x0002: ejecutable ET_EXEC |

La cabecera y el desensamblado son consistentes con código x86-64. Las secciones observadas incluyen código, datos de solo lectura y datos generales. Los identificadores automáticos de las funciones son compatibles con un binario sin nombres de símbolos disponibles para esas rutinas; no demuestran por sí solos qué procedimiento de eliminación de símbolos realizó el compilador o el distribuidor.

## 5. Análisis estático y reconstrucción del flujo

### 5.1. Identificación de la lógica de aplicación

El punto de entrada contiene una llamada de inicialización que recibe una dirección de código como argumento. En la rutina invocada se identificó una llamada indirecta compatible con la transferencia de control a la lógica principal de un programa C.

La función candidata contiene un mensaje solicitando una llave y operaciones que preparan un espacio local, reciben la entrada y eliminan caracteres de fin de línea. La condición de validación exige una longitud de 16 bytes. La observación de una comprobación de longitud y una lectura aparentemente limitada no demuestra que todo el programa esté libre de defectos de memoria.

El ensamblador muestra una secuencia compatible con protección de pila (lectura de un valor en FS y comprobación posterior). No se verificaron exhaustivamente las protecciones de seguridad del binario ni se confirmó su configuración de compilación.

### 5.2. Limitación del análisis automático

El primer pseudocódigo de la rutina de validación omitía las operaciones de transformación y mostraba advertencias de recuperación de la tabla de saltos. Interpretarlo literalmente habría llevado a una conclusión incorrecta sobre la lógica y el retorno de la función.

En el Listing se identificó una comprobación de rango seguida de una selección de dirección y un salto indirecto. La sección de datos de solo lectura contenía cinco entradas de puntero de ocho bytes. Se correlacionaron las entradas con los bloques de código correspondientes.

### 5.3. Corrección de la representación de Ghidra

Registré referencias de salto en los metadatos del proyecto y utilicé el script incorporado SwitchOverride.java para informar al descompilador de los destinos identificados. Inicialmente apareció una referencia duplicada; fue retirada antes de continuar.

La consola indicó la finalización del script y el descompilador mostró posteriormente una estructura switch con cinco ramas, junto con la advertencia esperada de que la tabla había sido ajustada manualmente. Esta intervención modificó el modelo de análisis de Ghidra, no el propósito ni el contenido de las instrucciones originales. No se documentó una comparación de hashes del ejecutable posterior a la intervención.

La recuperación de la firma de la función y de sus variables mejoró la trazabilidad de las conclusiones. El pseudocódigo sigue siendo una reconstrucción, no una recuperación exacta del código fuente.

### 5.4. Caracterización del intérprete

Se observaron cinco tipos de instrucción, incluyendo operaciones XOR, aritmética de suma, rotación de ocho bits y una comparación de valores. El estado de comparación comienza en verdadero y acumula resultados lógicos, de modo que una comparación negativa afecta a la decisión final.

Los datos empleados por el intérprete se encuentran en cuatro grupos contiguos de 16 bytes, consultados según la posición de la entrada. La secuencia de instrucciones incorpora un marcador de finalización.

La organización corresponde a un intérprete sencillo definido por el propio programa. La repetición de transformaciones reversibles y la presencia de constantes distribuibles en el ejecutable indican ofuscación de la validación; no existe evidencia suficiente para considerarlas un mecanismo criptográfico seguro.

## 6. Correlación de evidencias y validación

Se construyó separadamente un modelo matemático de las transformaciones para comprobar la interpretación de las instrucciones observadas.

| Comprobación | Resultado |
|---|---|
| Reversibilidad de rotaciones sobre todos los valores de un byte | 256/256 en la prueba del modelo |
| Consistencia de transformación sobre 16 posiciones y 256 valores por posición | 4096/4096 en la prueba del modelo |
| Coincidencia con los valores de referencia | 16/16, confirmada en la salida de la sesión |
| Salida esperada del laboratorio | Observada en la ejecución del ELF |
| Aceptación final | Confirmada mediante el calendario de la plataforma |

Las primeras pruebas corresponden al modelo matemático, no a cobertura binaria exhaustiva. Ejecuté el modelo en Windows, y después el ejecutable del reto en WSL. La salida observada y la marca de resuelto constituyen evidencias de éxito dentro del laboratorio.

No se dispone de una traza completa del proceso, registros de sistema, prueba de una versión corregida ni análisis del comportamiento ajeno a la ruta de validación. El informe no afirma que existan otras vulnerabilidades confirmadas.

## 7. Registro formal del hallazgo DES-01

| Campo | Evaluación |
|---|---|
| Identificador | DES-01 |
| Título | Dependencia de la ofuscación para la protección de una validación local |
| Clasificación orientativa | CWE-656: Reliance on Security Through Obscurity |
| Naturaleza | Debilidad de diseño demostrada en un entorno didáctico |
| Evidencia | Intérprete reconstruido, transformaciones reversibles y constantes locales; E-05 a E-12 |
| Impacto potencial | Pérdida de confidencialidad de valores que se pretendan mantener secretos mediante ofuscación |
| Severidad | Relevante para el diseño; no se asigna CVSS ni severidad de producción por falta de contexto real |
| Resultado histórico | Confirmado en el laboratorio, sin extrapolación a sistemas externos |

**Causa raíz:** confundir la complejidad de interpretar un mecanismo de validación con la capacidad de proteger de forma robusta los secretos que usa.

La clasificación CWE-656 es una referencia conceptual de nivel de clase. Su aplicabilidad en un producto real requiere conocer su arquitectura, el valor protegido, los actores y los límites de confianza. En particular, no se ha demostrado una vulnerabilidad de autenticación del lado servidor ni un compromiso de una infraestructura real.

## 8. Recomendaciones de prevención

1. **Diseño y límites de confianza.** No tratar un binario distribuido a usuarios como una ubicación confiable para custodiar secretos que otorguen privilegios. Si la arquitectura permite validación remota, mantener las decisiones críticas en un componente confiable y autenticado.
2. **Gestión de credenciales.** En sistemas que almacenan verificadores de contraseñas, emplear funciones de derivación adecuadas, sal única y parámetros de coste ajustados, según las guías OWASP. Para una aplicación genuinamente offline, revisar los requisitos y el modelo de amenazas antes de elegir un diseño.
3. **Criptografía revisada.** Usar algoritmos y bibliotecas públicas evaluadas; distinguir las transformaciones reversibles de los mecanismos de autenticación y almacenamiento de contraseñas.
4. **Defensa en profundidad.** Considerar la ofuscación como un coste adicional para el análisis, no como el control de protección principal.
5. **Distribución segura.** Revisar compilaciones para localizar secretos en artefactos, limitar la exposición de datos sensibles y establecer procedimientos de rotación cuando corresponda.
6. **Pruebas de regresión.** Validar entradas correctas, incorrectas y límites de longitud; comprobar propiedades de seguridad del diseño con independencia de que los detalles del código sean conocidos.

Estas medidas son propuestas para sistemas reales y no cambios solicitados al reto educativo.

## 9. Detección y respuesta Blue Team

| Área | Control o acción recomendada |
|---|---|
| Inventario | Identificar ejecutables y versiones mediante hashes y registros de distribución |
| Revisión de software | Inspeccionar artefactos autorizados para identificar secretos incorporados y decisiones de seguridad exclusivamente locales |
| Telemetría | Registrar eventos de autenticación y fallos, cuando el producto tenga un componente de validación confiable; evitar registrar credenciales o valores sensibles |
| Investigación | Correlacionar resultados de análisis estático y trazas de ejecución controlada; tratar advertencias del descompilador como límites de evidencia |
| Respuesta | Si se confirma exposición de secretos reales, evaluar su alcance y aplicar rotación, revocación y correcciones de arquitectura según el incidente |
| Entorno de laboratorio | Preferir máquinas virtuales aisladas, archivos de trabajo independientes y restricciones de red; WSL no debe asumirse como un aislamiento completo |

No se observaron incidentes en producción. Las acciones descritas son controles preventivos o respuestas condicionales, no eventos detectados en esta investigación.

## 10. Aprendizajes y áreas de mejora

| Aprendizaje | Evidencia y área de refuerzo |
|---|---|
| Identificación ELF | Se reconoció el formato de manera autónoma y se repasó la arquitectura |
| Binarios sin símbolos | Se localizó una candidata a la función principal mediante su relación con el punto de entrada |
| Llamadas indirectas | Se distinguió el parámetro que contiene un puntero de su dirección concreta |
| Hexadecimal | Se identificó correctamente 0x10; fue necesario reforzar la conversión de otros valores y la resta entre direcciones |
| Ensamblador y registros | Se reconocieron XOR y ADD; se introdujeron desplazamientos, OR, AL y rotación de bytes |
| Recuperación de flujo | Se reconstruyó una tabla de saltos y se corrigió un error de análisis automático |
| Referencias en Ghidra | Se reforzó la distinción entre origen y destino y se eliminó una referencia duplicada |
| Aritmética reversible | Se practicó la inversión en orden contrario y la aritmética limitada a ocho bits |
| Correlación de evidencias | Se distinguió la salida de un modelo matemático de la aceptación del programa y de la plataforma |
| Seguridad operativa | Debe reforzarse la captura de hash posterior y el aislamiento de binarios desconocidos |

La metodología utilizó razonamiento guiado, ejemplos didácticos, lectura de ensamblador y verificación independiente. Completé el reto sin utilizar las pistas oficiales, según el desarrollo de la sesión.

## 11. Limitaciones y conclusión

No se recibió el ejecutable original para reproducir independientemente su análisis o verificar el hash transcrito. Se interpretaron capturas del desensamblado, del pseudocódigo y de las salidas aportadas. Las pruebas del modelo no constituyen una auditoría completa del binario. El informe no contiene la entrada recuperada, la flag ni la pieza narrativa y no presenta procedimientos de explotación.

Se cerró el reto con evidencia de ejecución satisfactoria y aceptación en plataforma. El aprendizaje principal consiste en reconstruir el flujo de un programa incluso cuando falla el análisis automático, y en entender por qué una protección basada únicamente en ofuscación es insuficiente frente a un análisis autorizado de software.

**Referencias técnicas**

- MITRE CWE-656 — Reliance on Security Through Obscurity: https://cwe.mitre.org/data/definitions/656.html
- OWASP — Password Storage Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- Ghidra — repositorio oficial, discusión técnica de SwitchOverride.java: https://github.com/NationalSecurityAgency/ghidra/issues/4747
- Ghidra — guía oficial para referencias y análisis: https://ghidra.re/ghidra_docs/GhidraClass/Beginner/Introduction_to_Ghidra_Student_Guide.html

**Material privado:** El script con los valores de referencia del intérprete queda en el archivo privado para no divulgar material específico de resolución.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
