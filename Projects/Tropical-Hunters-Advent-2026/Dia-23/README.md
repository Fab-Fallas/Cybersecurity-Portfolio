# Día 23 — El sobre lacrado

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 23/24 |
| Categoría | Criptografía — ECDSA nonce reuse + AES-256-GCM |
| Dificultad | Difícil |
| Puntuación | 350 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Informe de análisis criptográfico y seguridad defensiva | Tropical Hunters — Adviento 2026**

| Campo | Registro |
|---|---|
| Fecha del reto | 23 de diciembre de 2026 |
| Fecha de cierre y documentación | 24 de diciembre de 2026 (Costa Rica, UTC−06:00) |
| Autor del reto | nightwing |
| Artefactos | ordenes.txt, sobre.bin |
| Resultado histórico | Resuelto y aceptado por la plataforma |
| Enfoque | Análisis criptográfico, correlación de firmas, gestión de claves y respuesta Blue Team |

## 1. Resumen ejecutivo

Se analizaron dos órdenes firmadas digitalmente mediante ECDSA sobre la curva P-256 y un archivo cifrado con AES-256-GCM, suministrados por un reto educativo autorizado. La documentación del ejercicio establecía una dependencia entre el secreto de firma y la llave utilizada para proteger el sobre.

La comparación de las firmas puso de manifiesto un componente público r idéntico en dos mensajes diferentes, mientras sus componentes s y sus resúmenes SHA-256 diferían. Esta anomalía era compatible con la reutilización de un valor secreto por mensaje en ECDSA. Mediante razonamiento algebraico en el dominio modular y verificaciones locales, el investigador evaluó esa hipótesis y comprobó la correspondencia con la clave pública anunciada.

El posterior descifrado autenticado del sobre permitió leer su contenido y obtener el resultado del ejercicio. La plataforma confirmó la aceptación de la flag. La causa del fallo no fue la ruptura de AES-256, SHA-256 o la curva P-256, sino el uso inseguro del secreto temporal de ECDSA y el acoplamiento de dos mecanismos criptográficos que debían mantener claves separadas.

El informe documenta los hallazgos, la evidencia y los controles defensivos, sin divulgar los secretos recuperados, la flag, la pieza narrativa ni un procedimiento reproducible de recuperación de claves.

## 2. Objetivos y alcance

- Preservar la identificación de los archivos originales mediante tamaños y huellas SHA-256.
- Identificar el sistema de firma, la curva elíptica, el formato de los mensajes y el esquema de cifrado autenticado.
- Distinguir una anomalía en la firma digital de una debilidad intrínseca del algoritmo simétrico.
- Correlacionar las firmas, los resúmenes de mensajes y la clave pública con las comprobaciones realizadas en el laboratorio.
- Interpretar la validación de la etiqueta GCM como evidencia criptográfica, diferenciándola de la aceptación en plataforma.
- Evaluar el riesgo derivado de la reutilización de un secreto por mensaje y de la falta de separación de claves.
- Proponer controles de generación, custodia, detección y respuesta ante posibles fallos de firma.

**Alcance:** archivos proporcionados expresamente por el reto Tropical Hunters y verificaciones realizadas localmente durante la investigación. No se evaluaron claves reales de terceros, infraestructura externa, servicios de firma en producción ni comunicaciones ajenas al ejercicio.

El análisis se desarrolló en Windows PowerShell 5.1 y Python, con uso de funciones de resumen y aritmética de enteros y de una biblioteca criptográfica para las verificaciones de curva elíptica y AES-GCM. No se registraron las versiones exactas de Python ni de la biblioteca instalada.

## 3. Preservación e inventario de evidencias

| Archivo | Tamaño inicial | SHA-256 inicial (transcripción de la sesión) |
|---|---:|---|
| ordenes.txt | 1 340 bytes | `3F23E213FFC738835A0BB7760605BA2E29E4E5AFE21CA07CE8037CFC555479BD` |
| sobre.bin | 308 bytes | `D776F256EB0E1282718814FD3FA1623215743535889901C1AF06F22F86B43360` |

Las huellas se obtuvieron mediante PowerShell. La primera presentación tabular truncaba los valores; se repitió la consulta con un formato de lista para registrar los 64 caracteres hexadecimales completos. Las dos huellas identifican archivos distintos y no diagnostican por sí mismas ninguna debilidad criptográfica.

No se documentó un hash posterior de los archivos ni se entregaron sus bytes completos al redactor del informe. Por ello, las huellas iniciales constituyen referencias de identificación, no una certificación independiente de que los artefactos permanecieron inalterados.

### Registro de evidencia

| ID | Evidencia | Observación |
|---|---|---|
| E-01 | Pantalla del reto | Categoría, dificultad, archivos y contexto del ejercicio |
| E-02 | Lectura de ordenes.txt | Algoritmos, curva, clave pública, mensajes, componentes de firma y reglas de serialización |
| E-03 | Inspección hexadecimal de sobre.bin | Prefijo de bytes visible, consistente con el empacado descrito en ordenes.txt |
| E-04 | Salida de PowerShell | Tamaños y huellas SHA-256 completas de ambos archivos |
| E-05 | Comparación de las firmas | Igualdad de r y diferencia de s para los dos mensajes |
| E-06 | Salida de analisis.py | Dos resúmenes SHA-256 diferentes, calculados sobre los mensajes del reto |
| E-07 | Comprobaciones de rango | Resultados afirmativos reportados durante la sesión durante la sesión |
| E-08 | Verificación de clave pública | Coincidencia de ambas coordenadas reportada durante la sesión |
| E-09 | Terminal de resolución | Sobre abierto y contenido legible, incluida la salida de finalización |
| E-10 | Plataforma web | Confirmación explícita de flag correcta |

E-07 y E-08 se registran como comprobaciones reportadas durante la sesión, no como registros de consola disponibles para una auditoría independiente. E-09 y E-10 cuentan con capturas de la sesión. No se incluyen esas capturas sin sanitizar porque contienen el resultado reservado del reto y, en el caso de la terminal, datos de la estación del investigador.

![Inventario de los mensajes firmados y del sobre cifrado, con sus huellas.](capturas/Dia-23-03.webp)

*Inventario de los mensajes firmados y del sobre cifrado, con sus huellas.*

## 4. Identificación de los mecanismos criptográficos

### 4.1. Firmas digitales

El archivo de instrucciones especifica los siguientes componentes:

| Elemento | Identificación |
|---|---|
| Algoritmo de firma | ECDSA |
| Curva | NIST P-256, también conocida como secp256r1 |
| Función de resumen | SHA-256 |
| Clave pública | Punto Q, representado mediante coordenadas Qx y Qy |
| Firma | Par de enteros (r, s) |
| Mensajes | Dos órdenes distintas, codificadas en ASCII |
| Canonicalización exigida por el reto | Bytes exactos del texto, sin comillas y sin salto de línea final |

Una firma digital permite comprobar la integridad y la autenticidad de un mensaje respecto de una clave pública confiable. No cifra el mensaje ni proporciona confidencialidad por sí misma. La asociación de la clave pública con una identidad real exige mecanismos adicionales de confianza que no forman parte de la simulación.

La definición de los parámetros de P-256 y de su dominio matemático se encuentra en NIST SP 800-186. ECDSA se especifica en FIPS 186-5 [1, 2].

### 4.2. Cifrado autenticado

El formato anunciado para sobre.bin es AES-256-GCM con una clave de 32 bytes. El diseño deriva esa clave mediante SHA-256 aplicado a la representación de 32 bytes, en orden big-endian, del secreto de firma ECDSA.

La estructura del sobre, según el formato declarado y el tamaño registrado, es:

| Componente | Longitud | Posición relativa |
|---|---:|---|
| Nonce (IV de GCM) | 12 bytes | Inicio |
| Texto cifrado | 280 bytes | A continuación del nonce |
| Etiqueta de autenticación | 16 bytes | Final |
| Total | 308 bytes | Archivo completo |

El tamaño del texto cifrado se deduce de la longitud total, descontando el nonce y la etiqueta; no se presenta como una medición independiente de una captura completa. No existe cabecera adicional según las instrucciones del reto. Los datos asociados (AAD) se declaran vacíos.

GCM combina confidencialidad del contenido con autenticación de los datos que protege. La etiqueta permite detectar una alteración o la ausencia de los parámetros criptográficos correctos durante el descifrado autenticado. El nonce de GCM es diferente, tanto en función como en requisitos de secreto, del valor k de ECDSA [1, 3].

## 5. Análisis criptográfico de la anomalía

### 5.1. Correlación de los mensajes y sus firmas

| Observación | Resultado |
|---|---|
| Mensajes | Diferentes |
| Clave pública anunciada | La misma para ambas órdenes |
| Componente r de ECDSA | Idéntico |
| Componente s de ECDSA | Diferente |
| Resúmenes SHA-256 de los mensajes | Diferentes |

El hallazgo relevante fue la igualdad de r entre firmas de mensajes diferentes asociadas a la misma clave pública. El componente r depende del punto de la curva obtenido a partir del secreto por mensaje. Una coincidencia es una señal de alerta de posible reutilización o relación entre valores temporales; la igualdad de r, aislada, no prueba que se haya empleado exactamente el mismo k.

La comparación posterior de las verificaciones del laboratorio permitió respaldar la hipótesis para este caso particular. No se observó una colisión de SHA-256 y no se evaluó la seguridad matemática general de la curva.

### 5.2. Importancia del secreto por mensaje

En ECDSA se utiliza una clave privada de larga duración, d, junto con un valor secreto por mensaje, k. La firma relaciona matemáticamente esos valores con el resumen del mensaje y los parámetros del grupo de la curva.

Si el secreto temporal se reutiliza de manera insegura en firmas de distintos mensajes, estas dejan de ser observaciones independientes. Su relación algebraica puede exponer la clave privada auténtica incluso cuando los algoritmos y tamaños de clave son adecuados.

Este problema resulta de la implementación o gestión del material criptográfico, no de una búsqueda exhaustiva sobre claves de 256 bits. FIPS 186-5 distingue la generación aleatoria y la generación determinista del valor secreto por mensaje; ambas deben implementarse de forma apropiada. RFC 6979 describe una construcción determinista para ECDSA [1, 4].

### 5.3. Aritmética modular y verificación

El ejercicio requirió distinguir las operaciones sobre los enteros del orden del grupo de las operaciones ordinarias en los números reales. Reconocí los términos comunes entre las expresiones de firma al comparar ambas ecuaciones y posteriormente repasé la noción de inverso multiplicativo modular.

La fase de comprobación incluyó la revisión del dominio válido de los valores evaluados y su correspondencia con las coordenadas de la clave pública publicada. Estas comprobaciones permiten descartar candidatos incompatibles con los parámetros anunciados. El resultado comunicado fue afirmativo para ambas coordenadas.

La correspondencia con una clave pública conocida aporta una evidencia más fuerte que obtener un entero situado en el rango permitido. No obstante, el informe no incluye los valores secretos, las operaciones de recuperación ni el script funcional, y no afirma que se haya realizado una verificación independiente de todas las firmas originales.

### 5.4. Dependencia insegura entre firma y cifrado

El mecanismo del reto utiliza una representación del secreto ECDSA como origen directo de la clave AES. De este modo, un fallo en el componente de firma puede afectar también a la confidencialidad y autenticación del sobre.

Aplicar SHA-256 a ese secreto no elimina la dependencia: si el material de origen queda expuesto, el resultado de la derivación también puede reproducirse. Esto no equivale a invertir SHA-256 ni a romper AES-GCM.

En una arquitectura real, las claves de firma y de cifrado deben tener propósitos separados y políticas de custodia independientes. Una función de derivación con separación de dominios puede ser apropiada cuando se aplica a un secreto raíz dedicado y dentro de un diseño aprobado; no convierte en una buena práctica reutilizar una clave privada de firma como origen de claves de cifrado.

FIPS 186-5 establece el propósito restringido de las claves ECDSA, mientras que NIST SP 800-57 Parte 1 Rev. 5, sección 5.2, explica la importancia de limitar el uso de una clave a su propósito [1, 5].

### 5.5. Diferencia entre los dos valores temporales

| Aspecto | ECDSA | AES-GCM |
|---|---|---|
| Valor | Secreto por mensaje k | Nonce o IV |
| Confidencialidad | Debe protegerse como material secreto | No requiere mantenerse secreto |
| Requisito principal | Generación segura apropiada para cada firma | Unicidad por clave de cifrado |
| Riesgo de uso incorrecto | Posible exposición del secreto de firma | Pérdida de garantías de confidencialidad y autenticación |
| Evidencia del reto | Anomalía en las firmas, corroborada por las comprobaciones | No se demostró repetición del nonce GCM |

Aunque ambos se denominan informalmente nonce en determinados contextos, no son intercambiables. Solo se recibió un sobre cifrado en este ejercicio; no existe evidencia suficiente para concluir que se repitió un IV de AES-GCM.

## 6. Correlación de evidencias y validación

| Control | Resultado registrado | Alcance de la comprobación |
|---|---|---|
| Identificación de archivos | Registrada | Huellas y tamaños iniciales; E-04 |
| Comparación de r | Coincidente | Anomalía en las dos firmas; E-02, E-05 |
| Comparación de s y hashes | Diferentes | Mensajes distintos; E-05, E-06 |
| Rango de los valores evaluados | Afirmativo, según estudiante | Coherencia con el dominio modular; E-07 |
| Correspondencia Qx y Qy | Afirmativa, según estudiante | Coherencia del material evaluado con la clave pública; E-08 |
| Descifrado autenticado | Exitoso, según ejecución local | Terminal con contenido del sobre; E-09 |
| Aceptación de la flag | Confirmada | Captura de la plataforma; E-10 |
| Integridad posterior de archivos | No comprobada | No se registraron huellas posteriores |

La biblioteca criptográfica empleada ofrece una operación de descifrado autenticado que verifica la etiqueta GCM antes de entregar el texto claro. Un fallo de autenticación puede deberse a una llave, nonce o AAD incorrectos, o a datos cifrados alterados; no identifica por sí mismo la causa [6].

En esta sesión se obtuvo contenido legible y el resultado fue aceptado por el reto. La combinación de comprobaciones locales, salida coherente y confirmación externa respalda el cierre educativo. No se ejecutó una prueba negativa modificando la etiqueta ni se verificó la versión exacta de la biblioteca, por lo que no se atribuyen al ejercicio pruebas de regresión que no fueron realizadas.

## 7. Registro formal de hallazgos

### CRYPTO-01 — Uso inseguro del secreto por mensaje de ECDSA

| Campo | Registro |
|---|---|
| Naturaleza | Debilidad criptográfica de implementación o gestión del secreto temporal |
| Evidencia | Repetición de r en distintas órdenes, diferencias de s y hash, verificaciones locales y resultado del reto |
| Causa raíz | Generación o asignación insegura del valor secreto por mensaje en el escenario simulado |
| Impacto potencial | Pérdida de confidencialidad de la clave privada y de la confianza en firmas futuras o maliciosamente generadas |
| Resultado histórico | Corroborado en el contexto del reto |
| Severidad | Alta relevancia potencial para una infraestructura de firma; no se asigna CVSS sin contexto de un sistema real |

La igualdad de r es un indicador que requiere investigación. El ejercicio no aporta el código del componente firmante y, por tanto, no permite determinar si el defecto fue un valor fijado, un fallo del generador aleatorio u otra causa de implementación específica.

### CRYPTO-02 — Falta de separación del material criptográfico

| Campo | Registro |
|---|---|
| Naturaleza | Dependencia de claves entre funciones de firma y cifrado |
| Evidencia | Especificación de la derivación de la clave AES en ordenes.txt y apertura autenticada del sobre |
| Causa raíz | Uso del secreto privado de firma como origen de la clave de cifrado |
| Impacto potencial | Propagación del compromiso desde la firma hacia la información protegida por el mecanismo simétrico |
| Resultado histórico | Confirmado como parte del diseño didáctico |
| Severidad | Riesgo de diseño relevante; no se asigna puntuación de producción |

Los hallazgos se refuerzan entre sí: el primero compromete potencialmente el material de firma y el segundo amplía las consecuencias de esa exposición. No se demostró una vulnerabilidad inherente de AES, de SHA-256 o de P-256 ni el compromiso de datos o identidades reales.

## 8. Recomendaciones de prevención

1. **Generación segura del secreto por mensaje.** Usar implementaciones ECDSA mantenidas y revisadas. Seleccionar generación aleatoria conforme al estándar, con fuente de aleatoriedad criptográfica adecuada, o generación determinista basada en el esquema aprobado para la aplicación.
2. **Custodia de material privado.** Limitar el acceso y la exportación de claves de firma. Cuando el modelo de amenazas lo justifique, usar hardware criptográfico o servicios de gestión de claves con controles de propósito, autorización y auditoría.
3. **Separación de claves.** Asignar material independiente a firma, cifrado y otras funciones. Para cifrado de sobres, considerar una clave de datos generada independientemente y protegida mediante una arquitectura de gestión de claves.
4. **Uso correcto de GCM.** Garantizar la unicidad de los IV por clave, utilizar longitudes de etiqueta adecuadas según el estándar aplicable y no procesar contenido si la autenticación falla.
5. **Especificación de formatos.** Establecer representaciones inequívocas, codificación de mensajes, límites, estructura de campos, parámetros de autenticación y control de versiones. Evitar ambigüedades que puedan introducir discrepancias durante la firma y verificación.
6. **Pruebas automatizadas.** Incorporar vectores conocidos de ECDSA y GCM, comprobaciones de firma sobre diferentes mensajes, pruebas de manejo de reinicios y concurrencia cuando afecten a la generación temporal y rechazos de entradas alteradas.
7. **Gestión del ciclo de vida.** Inventariar las claves, sus propósitos, propietarios y dependencias. Definir rotación, revocación, recuperación y retirada segura antes de que ocurra un incidente.

Las medidas son aplicables al diseño de sistemas reales según sus requisitos y no constituyen cambios efectuados en el reto.

## 9. Detección y respuesta Blue Team

| Área | Acción defensiva propuesta |
|---|---|
| Telemetría de firma | Registrar identificadores de clave, algoritmo, resultados de firma y metadatos públicos necesarios, bajo una política de minimización |
| Detección | Buscar coincidencias de r para la misma clave y curva, distinguiendo mensajes diferentes de duplicados legítimos del mismo mensaje |
| Correlación | Revisar el identificador o resumen del mensaje, versiones de componentes, reinicios, fuentes de aleatoriedad y cambios de configuración |
| Triaje | Tratar una recurrencia anómala como indicador de riesgo, no como confirmación automática; preservar registros y verificar el contexto |
| Contención | Si se confirma exposición de una clave real, detener su uso para nuevas firmas y restringir las operaciones afectadas conforme al plan de incidentes |
| Erradicación | Corregir la generación del secreto temporal, generar material nuevo e independiente y retirar o revocar las claves comprometidas según la arquitectura |
| Recuperación | Revisar firmas y objetos afectados, renovar las credenciales necesarias y reevaluar datos cifrados con claves dependientes |
| Mejora continua | Revisar pruebas de implementación, alertas y dependencias entre claves; validar la corrección antes de reanudar las operaciones |

La repetición determinista de una firma del mismo mensaje puede ser legítima; la regla de detección debe considerar el identificador de clave, curva y mensaje para reducir falsos positivos. Nunca deben almacenarse en logs los valores privados d, k, claves de cifrado ni contenido sensible innecesario. La capacidad de detectar incidentes dependerá de la telemetría disponible.

Si el riesgo alcanza información cifrada anteriormente, la rotación de claves no deshace una posible exposición histórica. La reevaluación debe considerar qué datos pudieron verse afectados y las obligaciones del entorno, sin asumir que todo material firmado o cifrado previamente fue comprometido.

No se detectó ni gestionó un incidente real; este apartado establece acciones condicionales de prevención y respuesta.

## 10. Aprendizajes y áreas de mejora

| Aprendizaje | Evidencia y área de refuerzo |
|---|---|
| Preservación de evidencia | Se registraron tamaños y hashes iniciales; se corrigió la salida truncada de PowerShell. Falta consolidar el hash posterior y compararlo con la referencia inicial. |
| Identificación de la capa vulnerable | Inicialmente se atribuyó el problema al cifrado AES. Se corrigió la hipótesis al distinguir la firma ECDSA y su valor secreto por mensaje. |
| Correlación de firmas | Se identificó que los componentes r coincidían y que los valores s eran distintos. Debe recordarse que la repetición de r es una señal, no una prueba aislada del mismo k. |
| Representación de mensajes | Se calcularon hashes sobre los bytes exactos indicados y se confirmó que eran distintos. Se reforzó el efecto de los saltos de línea y codificaciones. |
| Razonamiento algebraico | Se reconoció el término común al comparar las expresiones de firma. El concepto de inverso modular necesitó repaso; conecta con la aritmética practicada en el día 4. |
| Curvas elípticas | Se introdujo el orden del grupo y la comprobación de ambas coordenadas de una clave pública. Conviene profundizar en la representación matemática de puntos y escalares. |
| Uso de Python | Se trabajó de manera progresiva con hashes, enteros y verificaciones criptográficas. Es recomendable conservar versiones y resultados sanitizados para asegurar reproducibilidad. |
| Cifrado autenticado | Se distinguieron nonce, texto cifrado, etiqueta y datos asociados. Conviene practicar en ejemplos propios con claves de prueba el rechazo de etiquetas o AAD alterados. |
| Gestión de claves | Se comprendió por qué aplicar un hash a un secreto comprometido no crea independencia entre claves y por qué debe limitarse el uso de cada una. |
| Correlación final | Se diferenciaron las comprobaciones matemáticas, la apertura autenticada del archivo y la aceptación de la plataforma. |

**Plan de refuerzo:** practicar inversos modulares con números pequeños y sintéticos; revisar los fundamentos de ECDSA; diseñar una matriz de pruebas de autenticación GCM con datos propios; documentar versiones de herramientas y comparar huellas antes y después de cada laboratorio.

La sesión se desarrolló con razonamiento guiado y comprobaciones progresivas, evitando tratar la mera obtención de la flag como sustituto de la comprensión técnica.

## 11. Limitaciones y conclusión

Las fuentes primarias fueron las declaraciones contenidas en ordenes.txt, la inspección hexadecimal parcial, la conversación de trabajo y las capturas de trabajo. No se recibieron ambos archivos completos ni el script final para reproducir independientemente el experimento. Tampoco se dispone del código del firmante, de claves o registros de producción, de una segunda huella de los artefactos ni de una prueba negativa de la etiqueta de autenticación.

Por estas razones no se certifica un proceso criptográfico real, no se asigna CVSS y no se concluye que exista una causa específica de implementación más allá del uso inseguro del secreto temporal evidenciado en el laboratorio.

El día 23 se cerró satisfactoriamente, con aceptación explícita de la plataforma y avance acumulado de 23 de 24 retos.

La lección principal es que la seguridad de una construcción criptográfica depende tanto del uso correcto de sus parámetros y de la gestión de claves como de la elección de sus algoritmos. Una debilidad en un componente puede propagarse a otro cuando sus secretos están indebidamente vinculados. La detección temprana de anomalías, la separación de propósitos y la verificación autenticada son controles fundamentales.

**Referencias técnicas**

- [1] NIST FIPS 186-5 — Digital Signature Standard (DSS), especialmente secciones 6.2 y 6.3: https://csrc.nist.gov/pubs/fips/186-5/final
- [2] NIST SP 800-186 — Recommendations for Discrete Logarithm-based Cryptography: Elliptic Curve Domain Parameters: https://csrc.nist.gov/pubs/sp/800/186/final
- [3] NIST SP 800-38D — Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC: https://csrc.nist.gov/pubs/sp/800/38/d/final
- [4] RFC 6979 — Deterministic Usage of the Digital Signature Algorithm (DSA) and Elliptic Curve Digital Signature Algorithm (ECDSA): https://www.rfc-editor.org/rfc/rfc6979
- [5] NIST SP 800-57 Part 1 Rev. 5 — Recommendation for Key Management: Part 1, sección 5.2, Key Usage: https://doi.org/10.6028/NIST.SP.800-57pt1r5
- [6] Cryptography — documentación de cifrado autenticado, clase AESGCM: https://cryptography.io/en/latest/hazmat/primitives/aead/

**Material privado:** El script con parámetros criptográficos específicos del caso queda en el archivo privado para no divulgar el material completo de resolución.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
