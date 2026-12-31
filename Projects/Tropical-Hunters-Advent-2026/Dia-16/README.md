# Día 16 — Tres elfos, un mismo mensaje

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 16/24 |
| Categoría | Criptoanálisis / RSA (ataque de Håstad) |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: análisis criptográfico de una implementación vulnerable de RSA en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Categoría de análisis | Criptografía asimétrica / criptoanálisis |
| Dificultad y autor oficial del reto | No verificados |
| Evidencia original | `ordenes.txt` |
| Entorno | Windows, Python y PowerShell |
| Resultado histórico | Resuelto; flag aceptada por la plataforma |

## 1. Resumen ejecutivo

Se analizó un archivo que contenía tres copias cifradas de una misma orden del escenario CTF, destinadas a tres destinatarios distintos. Cada copia se había cifrado con una clave pública RSA diferente y un exponente público bajo, sin relleno criptográfico.

La inspección reveló tres módulos de 2.048 bits, un exponente público común igual a 3 y tres mensajes cifrados distintos. Se verificó que los módulos eran coprimos entre sí. Estas condiciones, junto con la reutilización del mismo mensaje sin relleno, permitieron plantear un ataque de difusión de Håstad.

Mediante el teorema chino del resto y una raíz cúbica entera exacta, se recuperó la representación numérica del mensaje. Se comprobó matemáticamente que el resultado era compatible con los tres cifrados originales y se convirtió a texto. La plataforma confirmó que la flag era correcta.

El resultado no demuestra una ruptura general de RSA ni requirió factorizar los módulos o conocer las claves privadas. Evidencia una debilidad de confidencialidad causada por el uso de RSA sin un esquema seguro de relleno y bajo condiciones matemáticas específicas.

## 2. Objetivos

- Identificar los parámetros públicos de las tres operaciones RSA.
- Determinar el tamaño real de los módulos y comprobar su coprimalidad.
- Evaluar la seguridad de cifrar el mismo mensaje para varios destinatarios sin relleno.
- Validar matemáticamente la hipótesis de difusión de Håstad.
- Recuperar localmente el mensaje sin factorizar los módulos ni extraer claves privadas.
- Contrastar el resultado con los tres valores cifrados.
- Documentar las implicaciones defensivas y recomendaciones para implementaciones criptográficas.

## 3. Preservación de evidencias

| Evidencia | Estado y finalidad |
|---|---|
| `ordenes.txt` | Texto suministrado por el reto con contexto, módulos públicos, exponentes y valores cifrados |
| `analisis_rsa.py` | Script local de análisis y validación; no contiene cambios intencionados sobre la evidencia de entrada |
| Salida de PowerShell | Registro de los tamaños de módulos, MCD, comprobaciones matemáticas y texto recuperado |
| Captura de SHA-256 | Referencia de integridad aportada al cierre |
| Captura de la plataforma | Confirmación de aceptación de la flag |

El hash de referencia fue aportado en una captura al finalizar la resolución:

```powershell
Get-FileHash .\ordenes.txt -Algorithm SHA256
```

**SHA-256 registrado de ordenes.txt:**

```text
BBD8F56CC3B7C3DF73924818444BAB98AB8C2A9D5A9BFA5E69EEE2D086E216E3
```

No se dispone de evidencia de un cálculo inicial previo al análisis, de una medición comparativa del original ni de un hash oficial de referencia. Por tanto, se documenta como referencia de integridad aportada al cierre, no como prueba de preservación comparativa desde la recepción.

La captura no sustituye una cadena de custodia formal. No se recibió el archivo original para verificar su hash independientemente.

## 4. Análisis inicial y formulación de hipótesis

El contenido del archivo describía tres órdenes interceptadas dirigidas a elfo.pino, elfo.canela y elfo.escarcha, cada una cifrada mediante una clave pública RSA individual. El enunciado afirmaba que las tres copias contenían el mismo mensaje y que no se utilizó relleno criptográfico.

Se identificaron los siguientes parámetros:

| Parámetro | Significado | Hallazgo |
|---|---|---|
| n | Módulo público | Tres valores distintos |
| e | Exponente público | Valor 3 en las tres copias |
| c | Representación numérica del mensaje cifrado | Tres valores distintos |
| m | Representación entera del mensaje original | Igual según el enunciado; hipótesis contrastada por el resultado |
| Relleno | Esquema de codificación criptográfica previo al cifrado | Ausente según el escenario |

Observé que el contenido consistía fundamentalmente en valores numéricos. Con orientación, se distinguió entre un texto codificado y los parámetros matemáticos de RSA.

**Hipótesis:** el envío del mismo mensaje sin relleno a tres destinatarios con módulos diferentes y exponente público 3 podría permitir recuperar su contenido mediante difusión de Håstad, siempre que se cumplieran las condiciones matemáticas necesarias.

No se asumió inseguridad por el solo hecho de que el exponente fuera bajo ni por el tamaño del archivo.

## 5. Validación de las condiciones matemáticas

Se extrajeron los módulos del contenido de ordenes.txt como números enteros usando Python. Se calculó su longitud en bits y el máximo común divisor de cada pareja mediante la biblioteca estándar.

| Comprobación | Resultado |
|---|---|
| Longitud del módulo n1 | 2.048 bits |
| Longitud del módulo n2 | 2.048 bits |
| Longitud del módulo n3 | 2.048 bits |
| MCD(n1, n2) | 1 |
| MCD(n1, n3) | 1 |
| MCD(n2, n3) | 1 |
| Exponentes e1, e2 y e3 | 3, 3, 3 |

El resultado MCD = 1 confirma que los módulos son coprimos por parejas para esta evidencia. No se detectó un factor común entre ellos. El tamaño de los módulos no evita el problema planteado, porque el procedimiento no necesita factorizar ninguno.

Además, RSA sin relleno trata el mensaje como un entero m menor que cada módulo válido utilizado para cifrarlo. Si se utiliza la misma representación entera en las tres operaciones, se cumple la condición matemática que permite recuperar su potencia mediante el sistema de congruencias.

![Comprobación de las longitudes de los parámetros RSA y sus relaciones de coprimalidad.](capturas/Dia-16-02.webp)

*Comprobación de las longitudes de los parámetros RSA y sus relaciones de coprimalidad.*

## 6. Fundamento criptográfico de la hipótesis

En el RSA sin relleno del ejercicio, el cifrado se representa mediante:

```text
c = m^e mod n
```

Si e = 3 y m es el mismo para los tres destinatarios, se obtienen las relaciones:

```text
c1 = m^3 mod n1
c2 = m^3 mod n2
c3 = m^3 mod n3
```

El teorema chino del resto permite identificar una solución única módulo N, donde N es el producto de los tres módulos coprimos. Si m es un entero no negativo menor que cada módulo, entonces su cubo también es menor que N. En esas condiciones, la solución CRT dentro del intervalo de 0 a N−1 coincide con m^3 como entero ordinario.

Una raíz cúbica entera exacta permite entonces recuperar el candidato m. La comprobación de que dicha raíz es exacta y reproduce los tres cifrados es esencial; una aproximación en coma flotante no es suficiente, especialmente con enteros de este tamaño.

La debilidad surge de la combinación de tres factores: mensaje idéntico sin relleno aleatorizado, exponente bajo y módulos diferentes coprimos. No se debe confundir con un ataque de factorización, con el ataque de módulo común ni con un fallo universal de RSA.

## 7. Recuperación mediante procesamiento local y validación

Se creó un script en Python que realizó las siguientes etapas:

1. Lectura de los parámetros públicos y cifrados desde la evidencia.
2. Comprobación del exponente y la coprimalidad.
3. Reconstrucción matemática mediante el teorema chino del resto.
4. Verificación de las congruencias resultantes.
5. Cálculo de una raíz cúbica entera y comprobación de exactitud.
6. Validación independiente contra los tres valores cifrados mediante exponenciación modular.
7. Conversión del entero recuperado a datos binarios y texto UTF-8.

El script procesó la evidencia localmente y mostró el resultado por pantalla. No efectuó conexiones de red ni modificó intencionadamente ordenes.txt. No se obtuvieron factores primos, claves privadas o credenciales.

La salida observada en PowerShell fue:

```text
Condiciones matematicas: OK
Reconstruccion CRT: OK
Raiz cubica exacta: OK
Validacion RSA: OK
```

La exactitud de la raíz y el recifrado coincidente con las tres entradas constituyen controles de validación del resultado. La coherencia matemática no demuestra por sí sola autenticidad o integridad criptográfica de la comunicación original ni permite atribuir su autoría real.

El script completo, los valores numéricos específicos y el mensaje recuperado se mantienen fuera de esta versión para evitar divulgar directamente la resolución del reto.

## 8. Resultados y correlación narrativa

El texto recuperado contenía una nueva pista geográfica que podía correlacionarse con las evidencias narrativas obtenidas en los retos 14 y 15.

| Hallazgo | Estado |
|---|---|
| Recuperación de texto legible | Confirmada por la salida del script |
| Raíz cúbica exacta | Confirmada por el script |
| Coincidencia con los tres cifrados | Confirmada por validación matemática en la ejecución observada |
| Flag | Aceptada por la plataforma |
| Pieza narrativa 16/24 | Conservada en el registro privado |
| Ubicación de Santa | No confirmada; solo se obtuvieron pistas del escenario |

La aceptación de la flag confirma la resolución del reto. La pista geográfica concreta y la flag literal no se reproducen en este documento.

## 9. Aplicación en el mundo real: recomendaciones Blue Team

Una clave de gran tamaño no garantiza confidencialidad si el protocolo o el modo de uso del algoritmo es inseguro.

| Riesgo | Control defensivo recomendado |
|---|---|
| RSA aplicado directamente al mensaje sin relleno seguro | Emplear esquemas y bibliotecas criptográficas aprobados, como RSA-OAEP cuando el protocolo requiera cifrado RSA |
| Reutilización del mismo mensaje sin aleatorización | Utilizar un esquema de cifrado con propiedades de seguridad apropiadas y aleatorización según el estándar aplicado |
| Dependencia excesiva del tamaño de clave | Revisar de forma conjunta algoritmo, parámetros, esquema de relleno, administración de claves y protocolo |
| Implementaciones criptográficas personalizadas | Preferir bibliotecas mantenidas, diseños establecidos y revisión especializada |
| Exposición de comunicaciones históricas mediante un esquema débil | Identificar sistemas y datos afectados; planificar migración, rotación de claves si corresponde y evaluación del impacto |
| Ausencia de pruebas de implementación | Incorporar pruebas de seguridad y revisión de configuraciones para detectar usos inseguros del cifrado |

Para comunicaciones de datos, se recomienda utilizar un protocolo establecido de cifrado híbrido y autenticado en lugar de diseñar un mecanismo criptográfico propio. Aumentar solamente el tamaño del módulo o cambiar el exponente no soluciona todos los riesgos del RSA sin relleno.

Estas son recomendaciones generales de diseño y respuesta defensiva. No se auditaron ni modificaron sistemas reales durante el reto.

## 10. Registro de aprendizaje y áreas de mejora

| Competencia | Desempeño observado | Refuerzo recomendado |
|---|---|---|
| Reconocimiento de parámetros RSA | Identificó inicialmente la estructura numérica; necesitó guía para distinguir n, e y c | Practicar claves públicas, mensajes cifrados y aritmética modular |
| Reconocimiento de la debilidad | Comprendió la relevancia del exponente compartido y la ausencia de relleno con orientación | Comparar uso de RSA sin relleno y esquemas estandarizados |
| Validación matemática | Ejecutó las comprobaciones de tamaño y coprimalidad | Reforzar máximo común divisor y números coprimos |
| CRT y raíz cúbica | Aplicó el procedimiento en Python de manera guiada | Practicar sistemas de congruencias e inversos modulares con ejemplos pequeños |
| Validación de resultados | Comprobó reconstrucción CRT, raíz exacta y recifrado coincidente | Mantener controles independientes, no depender solo de texto legible |
| Preservación | Aportó un hash de referencia al cierre | Registrar siempre SHA-256 inicial y comprobarlo al finalizar |
| Evaluación de seguridad criptográfica | Identificó que una clave grande no basta para compensar una implementación deficiente | Separar seguridad del algoritmo, implementación y protocolo |

El ejercicio introdujo conceptos matemáticos más avanzados que los retos anteriores. La recuperación fue guiada mediante un script, por lo que no se considera dominio autónomo de CRT o de Håstad; se deja como un área prioritaria de práctica.

## 11. Limitaciones y conclusión

Este informe se fundamenta en el contenido de ordenes.txt compartido como texto, las capturas de resultados y SHA-256 y la validación de la plataforma. El archivo binario original no se recibió para verificar el hash ni reproducir el procedimiento de manera independiente. El hash inicial comparativo no quedó documentado antes del análisis, y no se realizó una cadena de custodia formal.

No se identificó una vulnerabilidad de RSA de propósito general, no se factorizaron módulos y no se recuperaron claves privadas. La validez del resultado está circunscrita a la evidencia concreta de un escenario CTF con parámetros y condiciones específicas. No se verificaron la categoría, dificultad ni autor oficiales del reto; la categoría indicada es una clasificación propia del análisis.

El reto permitió comprender la importancia de evaluar no solo la fortaleza teórica de un algoritmo, sino también su utilización y sus propiedades de seguridad. La combinación de análisis de parámetros, validación matemática y recifrado del mensaje permitió recuperar y confirmar la información del escenario de manera reproducible en el equipo de análisis.

**Nota de publicación:** documento destinado al aprendizaje y eventual portafolio profesional. Revisar las normas del evento antes de publicar. Mantener privados los valores completos del reto, la flag, la pieza narrativa, el mensaje recuperado y el script de resolución.

## Código de análisis local

- [`analisis_rsa.py`](scripts/analisis_rsa.py)

Los scripts requieren las evidencias autorizadas originales y pueden generar resultados locales que no deben publicarse. Consulta [la guía de scripts](../docs/SCRIPTS.md).

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
