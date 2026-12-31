# Día 12 — Susurros por DNS

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 12/24 |
| Categoría | Network Forensics / DNS Tunneling |
| Dificultad | Media |
| Puntuación | 150 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team. Análisis de una captura de tráfico en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Dificultad | No verificada |
| Puntuación y autor del reto | No verificados |
| Evidencia original | `taller.pcap` |
| Entorno | Windows, PowerShell, Wireshark 4.6.7, Python 3.14 y pypdf 7.4.2 |
| Resultado histórico | Resuelto; flag validada por la plataforma |

## 1. Resumen ejecutivo

Se investigó una captura de red de 796 paquetes para determinar si un equipo del taller presentaba actividad DNS anómala. Se aisló el tráfico del host de interés, se detectaron consultas repetidas con subdominios estructurados y se planteó la hipótesis de una transferencia fragmentada de información mediante DNS.

Mediante Wireshark y procesamiento local en Python, se identificaron 132 consultas sospechosas, correspondientes a 116 fragmentos únicos y 16 duplicados idénticos. La secuencia completa, sin identificadores faltantes, permitió reconstruir un documento PDF de 1.299 bytes. El contenido se extrajo mediante análisis estático con pypdf y la flag fue aceptada por la plataforma.

En el escenario simulado, el hallazgo es consistente con exfiltración mediante DNS. No se observó una conexión directa a la dirección IP devuelta por las respuestas DNS; por tanto, no debe confundirse resolución de nombres con conectividad directa al destino.

## 2. Objetivos

- Identificar tráfico anómalo y su posible origen.
- Diferenciar consultas y respuestas DNS de conexiones directas.
- Identificar indicadores de transferencia fragmentada mediante DNS.
- Preservar el archivo original y trabajar sobre derivados.
- Reconstruir y validar los datos observados de forma local, sin ejecutarlos.
- Proponer controles de detección y respuesta aplicables a un SOC.

## 3. Preservación de la evidencia

| Evidencia | Propósito | Estado |
|---|---|---|
| `taller.pcap` | Captura original, 95.403 bytes reportados | Abierta en Wireshark sin iniciar captura en vivo; SHA-256 inicial no registrado |
| `dns_sospechoso.csv` | Exportación de las consultas mostradas por el filtro | 132 registros; copia analizada y hash calculado |
| `analisis_dns.py` | Script local de procesamiento forense | Ejecutado en PowerShell |
| `evidencia_recuperada.bin` | Evidencia derivada de la reconstrucción | 1.299 bytes; firma PDF 1.4, hash coincidente |
| Capturas de pantalla | Registro de los filtros, ejecución y validación | Evidencia visual de la sesión; no sustituyen al PCAP original |

**SHA-256 del CSV compartido:**

```text
09e3fd69a5fce80059c15dcba999edb713406eb4684d4966a7125ca6b51cb3f1
```

**SHA-256 de la evidencia reconstruida:**

```text
a11011d666181db1a963d431cdaf93762a3d3c19b5c6b02c656f45684b9422ec
```

El hash del PDF se obtuvo en la ejecución local y se corroboró reproduciendo la reconstrucción a partir de la copia del CSV compartido. No se dispone de un hash de referencia publicado para el PDF original, ni del hash inicial del PCAP; por ello, la coincidencia demuestra reproducibilidad del derivado, no autenticidad del original ni una cadena de custodia completa.

## 4. Análisis inicial y formulación de hipótesis

La captura incluía consultas DNS ordinarias, respuestas y establecimientos de conexiones TCP.

Se filtró el tráfico del host de interés:

```wireshark
ip.addr == 10.12.24.37
```

Se observaron consultas hacia servicios internos y dominios conocidos, así como numerosas consultas a subdominios de `x.traviesos-c2.lat`. Estas últimas mostraban prefijos numéricos, cadenas de apariencia codificada y respuestas repetidas con la dirección `203.0.113.66`.

**Hipótesis inicial:** el host estaba utilizando DNS para transportar datos fragmentados, posiblemente como canal de exfiltración dentro del escenario CTF.

La apariencia aleatoria de una etiqueta, por sí sola, no demuestra un túnel DNS. La hipótesis se apoyó en el conjunto de señales y se contrastó con la reconstrucción posterior.

![Entorno Wireshark antes de abrir el archivo de tráfico. Esta captura acredita la preparación de la herramienta, no el hallazgo DNS.](capturas/Dia-12-03.webp)

*Entorno Wireshark antes de abrir el archivo de tráfico. Esta captura acredita la preparación de la herramienta, no el hallazgo DNS.*

## 5. Correlación y validación de la actividad DNS

| Indicador | Valor observado | Interpretación |
|---|---|---|
| Host de interés | `10.12.24.37` | Origen de las consultas analizadas |
| Resolver interno | `10.12.24.10` | Destino de las consultas DNS del host |
| Dominio de interés | `x.traviesos-c2.lat` | Subdominios repetidos con patrón estructurado |
| Respuesta DNS observada | `203.0.113.66` | Dirección devuelta en múltiples respuestas; no demuestra conexión directa |
| Protocolo | DNS sobre UDP, puerto 53 | Transporte observado en los paquetes examinados |
| Patrón | Identificador numérico y etiqueta alfanumérica | Compatible con fragmentación de datos |

El filtro:

```wireshark
ip.dst == 203.0.113.66
```

no devolvió resultados en la captura. Esto permite afirmar que no se observaron paquetes dirigidos a esa IP en el archivo analizado, pero no demuestra que nunca existiera tráfico fuera de la captura ni identifica al receptor final de las consultas.

Se aislaron únicamente las solicitudes del host al dominio de interés:

```wireshark
ip.src == 10.12.24.37 && dns.flags.response == 0 && dns.qry.name contains "traviesos-c2.lat"
```

El filtro mostró 132 de 796 paquetes (16,6 %). Se exportaron las disecciones mostradas al CSV para evitar procesar manualmente las consultas y excluir respuestas de la reconstrucción.

## 6. Análisis de fragmentos y reconstrucción

Al inspeccionar las consultas, se identificó una estructura regular: un identificador de tres dígitos, un separador y una etiqueta de datos. Los identificadores no seguían el orden temporal de captura.

Razoné que dichos números podían representar posiciones de fragmentos. Propuse ordenar y concatenar los datos antes de decodificarlos. La inspección del alfabeto (letras y dígitos del 2 al 7) apoyó la hipótesis de Base32.

El análisis automatizado del CSV siguió este flujo:

1. Lectura de los registros con `csv.DictReader`.
2. Extracción y validación del patrón observado.
3. Eliminación únicamente de duplicados con contenido idéntico; detección de posibles conflictos.
4. Comprobación de continuidad y reconstrucción de la secuencia por identificador.
5. Decodificación local de los datos y cálculo de SHA-256.
6. Guardado de la evidencia derivada sin sobrescribir archivos existentes.

El script trata la entrada como datos y no transmite tráfico ni ejecuta la evidencia. Se conserva como material de laboratorio; se omite el código específico de resolución en esta versión del write-up para evitar publicar una solución completa sin autorización del evento.

| Métrica | Resultado |
|---|---:|
| Paquetes en la captura original | 796 |
| Consultas DNS seleccionadas | 132 |
| Identificadores únicos | 116 |
| Consultas duplicadas adicionales | 16 |
| Identificadores faltantes | 0 |
| Conflictos entre duplicados | 0 |
| Bytes recuperados | 1.299 |

La coincidencia del alfabeto no era prueba suficiente de Base32. La decodificación exitosa y la estructura coherente del archivo recuperado validaron esa hipótesis en este laboratorio.

## 7. Identificación y análisis estático de la evidencia

El archivo reconstruido se guardó con extensión `.bin`, pero sus primeros bytes indicaban el formato PDF:

```text
%PDF-1.4
```

La reconstrucción independiente verificó además la presencia del marcador final `%%EOF`. Se utilizó pypdf para extraer texto sin abrir el documento en un visor ni ejecutar contenido embebido. El resultado correspondió a un documento narrativo del escenario del reto.

El análisis estático reduce la exposición frente a la ejecución de material desconocido, pero no sustituye un entorno aislado cuando se trabaja con muestras reales no confiables.

En la plataforma se introdujo la flag recuperada y se mostró la confirmación de respuesta correcta. La flag literal y la pieza narrativa 12/24 se conservan de manera privada y se omiten en esta versión.

## 8. Aplicación en el mundo real: detección y respuesta

En un SOC, las siguientes señales justificarían investigar un posible abuso del DNS:

- Frecuencia elevada de subdominios únicos para un mismo dominio base.
- Etiquetas largas o de apariencia codificada, con estructura repetitiva.
- Consultas concentradas en un host, con patrones anómalos respecto de su línea base.
- Coincidencia con alertas del EDR, registros del resolver y eventos del firewall.

Ningún indicador aislado debería disparar una conclusión definitiva. Servicios legítimos también pueden utilizar identificadores largos o consultas repetitivas.

### Recomendaciones defensivas

| Fase | Acción recomendada |
|---|---|
| Detección | Centralizar registros DNS y aplicar detecciones basadas en frecuencia, longitud y unicidad de subdominios; considerar el contexto de cada host |
| Investigación | Correlacionar intervalos de tiempo, host, consultas, procesos y telemetría de red |
| Contención | Si se confirma un incidente real, aislar el host conforme al procedimiento de respuesta y bloquear el dominio malicioso validado |
| Mitigación | Restringir el uso de resolvers no autorizados, revisar políticas de DNS de salida y proteger los registros |
| Recuperación | Identificar los datos afectados, eliminar la causa del incidente y verificar que el comportamiento anómalo haya cesado |

Estas acciones son recomendaciones para un escenario real; no se realizaron sobre infraestructura productiva durante el CTF.

## 9. Registro de aprendizaje y áreas de mejora

| Competencia | Desempeño / observación | Refuerzo recomendado |
|---|---|---|
| Detección de anomalías DNS | Identificó la IP recurrente y propuso un túnel | Practicar comparación con líneas base y falsos positivos |
| Razonamiento forense | Identificó por cuenta propia la posible función de los prefijos y propuso ordenar y unir fragmentos | Mantener validaciones de continuidad, duplicados y conflictos |
| Resolución DNS frente a conexión | Se distinguieron tras el filtro sin resultados | Reforzar la diferencia entre respuesta DNS y sesión de red |
| Reconocimiento de codificación | Requirió ayuda para recordar Base32 | Practicar alfabetos de Hex, Base32 y Base64, sin confundir codificación y cifrado |
| Wireshark | Requirió orientación para exportar CSV en lugar de PCAP | Practicar exportación de paquetes mostrados y disecciones |
| Python y PowerShell | Lectura de CSV y automatización guiadas; error inicial por extensión de archivo | Reforzar manejo de rutas, extensiones, cadenas y diccionarios |
| Integridad y custodia | Hash reproducible del derivado; hash inicial del PCAP no registrado | Calcular y registrar hashes de evidencias originales antes de analizar |
| Identificación de archivos | Se identificó un PDF mediante su firma, no por su extensión | Practicar reconocimiento y análisis estático de formatos |

La principal fortaleza fue el razonamiento autónomo para proponer una reconstrucción y validar la hipótesis con evidencia, antes de automatizar el procesamiento.

## 10. Limitaciones

- El PCAP original no se volvió a auditar de forma independiente durante la preparación de este documento; el análisis de sus filtros y respuestas se fundamenta en las capturas compartidas.
- La copia CSV solo contiene las consultas seleccionadas, por lo que no permite reconstruir por sí sola todas las comunicaciones de red.
- No se identificó un proceso específico del host ni se confirmó un servidor C2 real.
- No se dispone de hash de referencia del documento previo a la transferencia ni de cadena de custodia formal.
- El título descriptivo, categoría y recomendaciones se adoptaron para el informe. No se han verificado el nombre oficial, dificultad, puntuación ni autor del reto.

## 11. Conclusión

El reto permitió pasar de observaciones de red a una hipótesis de transferencia de datos mediante DNS, contrastarla con una reconstrucción reproducible y obtener evidencia documental interpretable. La flag fue aceptada por la plataforma, confirmando la resolución del escenario.

La experiencia reforzó competencias de análisis de tráfico, detección y correlación de indicadores, scripting forense, identificación de formatos e investigación basada en evidencia. En un incidente real, estos hallazgos deberían complementarse con telemetría de endpoints, registros del resolver, procedimientos de preservación y validación de alcance.

**Nota de publicación:** documentación preparada para el registro personal y eventual portafolio técnico. Revisar las normas del evento antes de publicar incluso una versión sin flags; no incluir la pieza narrativa, el PDF recuperado ni el script específico sin autorización.

## Código de análisis local

- [`analisis_dns.py`](scripts/analisis_dns.py)

Los scripts requieren las evidencias autorizadas originales y pueden generar resultados locales que no deben publicarse. Consulta [la guía de scripts](../docs/SCRIPTS.md).

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
