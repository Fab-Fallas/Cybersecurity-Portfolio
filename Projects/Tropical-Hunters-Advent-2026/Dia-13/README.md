# Día 13 — El alumbrado se volvió loco

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 13/24 |
| Categoría | Forensics / Tareas programadas |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: investigación de una tarea programada sospechosa y correlación entre fuentes de evidencia en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Autor del reto | nightwing |
| Evidencia original | `triage_alumbrado.zip` |
| Equipo bajo investigación | ALUMBRADO-01 (`10.12.24.50`) |
| Entorno | Windows y PowerShell |
| Resultado histórico | Resuelto; flag validada por la plataforma |

## 1. Resumen ejecutivo

Se investigó un comportamiento anómalo del sistema de iluminación del taller a partir de una colección de tareas programadas, configuración del controlador y registros de aplicación y firewall.

La agrupación de 124 eventos reveló una secuencia de detención del servicio, carga de una configuración de origen desconocido, inicio del servicio y consumo eléctrico anómalo. El análisis estático de la tarea ActualizarFocos mostró una programación coincidente con los registros, ejecución bajo SYSTEM y un comando PowerShell codificado que modificaba el patrón de iluminación, pretendía comunicar el nombre del equipo a un dominio sospechoso y reiniciaba el servicio.

Se recuperó el contenido del patrón mediante transformaciones exclusivamente locales, sin ejecutar la tarea original. Además, el firewall registró tráfico TCP saliente permitido hacia la misma IP identificada en el reto del día 12.

Los hallazgos son consistentes con una alteración planificada del controlador y posible señalización hacia infraestructura sospechosa del laboratorio. La correlación no demuestra por sí sola quién creó la tarea, la entrega exitosa del POST ni causalidad absoluta entre todas las acciones.

## 2. Objetivos

- Preservar una referencia de integridad de la evidencia original.
- Identificar eventos anómalos y reconstruir una línea temporal UTC.
- Analizar tareas programadas, contexto de ejecución y comandos codificados sin ejecutarlos.
- Recuperar cambios de configuración mediante operaciones de solo lectura.
- Correlacionar registros de aplicación, tareas y firewall.
- Relacionar indicadores con un incidente previo y plantear controles defensivos.

## 3. Preservación e inventario de evidencias

Según LEEME.txt, el equipo de respuesta del taller recolectó el triage el 5 de diciembre de 2026 a las 09:15 UTC. Antes del análisis de contenido se registró el SHA-256 del ZIP mediante PowerShell.

```powershell
Get-FileHash .\triage_alumbrado.zip -Algorithm SHA256
```

**SHA-256 registrado en la captura de trabajo:**

```text
40804FD969E6D12ECD7833869D996C83D26ACFC7D7DDC74EF10292C4E04A269D
```

El hash constituye una referencia inicial para detectar modificaciones posteriores del mismo archivo. No se contó con un hash oficial de comparación ni se realizó una nueva verificación al finalizar el análisis. No acredita por sí solo la autenticidad del archivo.

Se trabajó sobre los archivos extraídos, sin ejecutar las tareas originales.

| Artefacto | Tamaño (bytes) | Utilidad |
|---|---:|---|
| `LEEME.txt` | 362 | Contexto de recolección y zona horaria |
| `config/alumbrado.ini` | 702 | Configuración y efectos del controlador |
| `registros/alumbrado_log.csv` | 8.410 | Bitácora del controlador |
| `registros/pfirewall.log` | 29.386 | Registro del firewall de Windows |
| `tareas/ActualizarFocos.xml` | 8.478 | Tarea de interés para análisis estático |
| `tareas/ApagarArbol.xml` | 3.480 | Tarea programada exportada |
| `tareas/EncenderArbol.xml` | 3.502 | Tarea programada exportada |
| `tareas/RespaldoConfig.xml` | 3.646 | Tarea programada exportada |
| `tareas/SincronizarHora.xml` | 3.426 | Tarea programada exportada |

Se inventariaron nueve archivos. El contenido de las cuatro tareas distintas de ActualizarFocos no se examinó en profundidad; sus nombres no demuestran legitimidad.

![Inventario de archivos obtenidos de la evidencia de laboratorio.](capturas/Dia-13-03.webp)

*Inventario de archivos obtenidos de la evidencia de laboratorio.*

## 4. Análisis inicial y formulación de hipótesis

La bitácora contiene los campos timestamp_utc, zona, evento y detalle. Inicialmente se observaron respaldos, encendidos programados y mediciones de sensores compatibles con el funcionamiento cotidiano del sistema.

Se agruparon los eventos por categoría:

```powershell
Import-Csv .\triage_alumbrado\registros\alumbrado_log.csv |
    Group-Object evento |
    Sort-Object Count -Descending |
    Format-Table Count, Name
```

| Evento | Cantidad |
|---|---:|
| SENSOR | 43 |
| ENCENDIDO | 40 |
| APAGADO | 36 |
| SERVICIO | 2 |
| ERROR | 1 |
| CONFIG | 1 |
| RESPALDO | 1 |
| **Total** | **124** |

Se priorizaron SERVICIO, CONFIG y ERROR por su relevancia y baja frecuencia. La rareza de un evento no constituye una prueba de malicia.

**Hipótesis:** la carga de un patrón desconocido podría haber sido provocada por una tarea programada y relacionada con el comportamiento anómalo del alumbrado.

## 5. Reconstrucción de la línea temporal

Se filtraron las tres categorías de interés y se ordenaron por timestamp_utc. También se convirtieron los horarios declarados en el XML a UTC a partir de su desplazamiento explícito UTC−6.

| Fecha y hora (UTC) | Fuente | Evento observado |
|---|---|---|
| 05/12/2026 05:51:37 | XML, RegistrationInfo | Fecha declarada de registro de la tarea |
| 05/12/2026 08:30:00 | XML, StartBoundary | Hora programada; no es un registro de ejecución efectiva |
| 05/12/2026 08:30:01.114 | Bitácora | Servicio AlumbradoCtl detenido |
| 05/12/2026 08:30:02 | Firewall | Tráfico TCP/443 saliente permitido hacia IP sospechosa |
| 05/12/2026 08:30:02 | Firewall | Tráfico UDP/53 saliente permitido hacia resolver interno |
| 05/12/2026 08:30:03.402 | Bitácora | Carga de patron_activo.txt, origen desconocido |
| 05/12/2026 08:30:03.877 | Bitácora | Servicio AlumbradoCtl iniciado |
| 05/12/2026 08:32:00.000 | Bitácora | Consumo fuera de rango en fachada: 4.120 W |
| 05/12/2026 09:15:00 | LEEME | Recolección del triage según metadatos declarados |

La cercanía temporal fortalece la hipótesis de una alteración programada. Los registros de firewall tienen precisión de segundos y proceden de una fuente distinta a la bitácora; no permiten reconstruir el orden exacto de cada instrucción del script. El orden de las instrucciones estáticas tampoco equivale necesariamente al orden de generación de eventos por la aplicación.

## 6. Análisis estático de la tarea programada

ActualizarFocos.xml destacaba por su tamaño superior al de las otras tareas. Se inspeccionó como texto, sin importarlo al Programador de tareas.

| Campo XML | Hallazgo |
|---|---|
| URI | Alumbrado/ActualizarFocos |
| Autor registrado | TALLER\elfo.temporal |
| Fecha de registro declarada | 04/12/2026 23:51:37 UTC−6 |
| Inicio programado | 05/12/2026 02:30:00 UTC−6 = 08:30 UTC |
| Frecuencia | Diaria |
| Principal | SID S-1-5-18 (SYSTEM) |
| Nivel de ejecución | HighestAvailable |
| Oculta | Sí |
| Acción declarada | PowerShell con argumentos codificados |

La combinación de tarea oculta, ejecución privilegiada, argumentos codificados y coincidencia con un cambio inesperado amerita investigación. Cada indicador individual puede tener usos legítimos.

El campo Author es metadato declarado, no prueba de identidad. Para atribuir autoría real sería preciso correlacionar registros de autenticación, creación y modificación de tareas, además de otros eventos del endpoint.

### Comportamiento identificado

El valor EncodedCommand se decodificó como Base64 y texto UTF-16LE mediante conversiones de datos en PowerShell. No se invocó el comando recuperado.

| Comportamiento declarado | Relevancia defensiva |
|---|---|
| Consulta de la propia tarea y su StartBoundary | Dependencia del horario configurado |
| Conversión de zona horaria y derivación de una clave a partir de la fecha | Ocultamiento dependiente del tiempo |
| Lectura del campo patron_extra de alumbrado.ini | Fuente del patrón alternativo |
| Decodificación Base64 y transformación XOR | Recuperación de datos ocultos |
| Escritura de patron_activo.txt | Modificación declarada del patrón |
| Solicitud HTTP POST sobre HTTPS hacia un dominio sospechoso, con el nombre del equipo en el cuerpo | Posible señalización o reconocimiento |
| Reinicio de AlumbradoCtl | Acción compatible con el cambio de estado registrado |

El análisis estático revela qué pretendía realizar el comando. No demuestra que todas las instrucciones se ejecutaran o completaran exitosamente.

## 7. Recuperación del patrón y validación

La sección de efectos de alumbrado.ini contenía el campo patron_extra, de apariencia codificada. Se relacionó con la lógica de Base64 seguida de XOR utilizando una clave derivada de la fecha y hora local de inicio de la tarea.

Se distinguieron dos referencias temporales:

- UTC para correlacionar la bitácora y el firewall.
- Hora local UTC−6, tal como indica el código, para interpretar la transformación.

Identifiqué por cuenta propia la clave a partir de la fecha y hora programadas. Se diseñó un procedimiento separado de solo lectura que cargó la configuración y reprodujo exclusivamente las transformaciones de datos. El resultado se mostró como texto, sin efectuar las acciones originales de escritura, comunicación web o reinicio.

El patrón recuperado contenía una secuencia narrativa de iluminación asociada al escenario. La plataforma confirmó que la flag era correcta. Se conserva la pieza narrativa 13/24 en el registro privado del reto.

La clave exacta, el comando codificado, el script específico de recuperación, la flag y la pieza narrativa se omiten intencionadamente en esta versión para evitar divulgar soluciones protegidas del evento.

## 8. Correlación del firewall y del incidente anterior

Se confirmó que el registro de firewall utiliza UTC y se seleccionó el intervalo relevante:

```powershell
Select-String -Path .\triage_alumbrado\registros\pfirewall.log -Pattern "2026-12-05 08:30:"
```

| Línea | Fecha y hora UTC | Acción | Protocolo | Origen | Destino | Dirección | PID |
|---:|---|---|---|---|---|---|---:|
| 320 | 05/12/2026 08:30:02 | ALLOW | TCP | 10.12.24.50:51545 | 203.0.113.66:443 | SEND | 5120 |
| 321 | 05/12/2026 08:30:02 | ALLOW | UDP | 10.12.24.50:51544 | 10.12.24.10:53 | SEND | 1844 |

Reconocí de manera autónoma la misma dirección IP que devolvían las consultas DNS del día 12.

| Reto | Host de interés | Indicador compartido | Evidencia diferenciadora |
|---|---|---|---|
| Día 12 — DNS tunneling | 10.12.24.37 | 203.0.113.66; dominio traviesos-c2.lat | Respuestas DNS recurrentes con esa IP, sin paquetes observados dirigidos directamente a ella en el PCAP |
| Día 13 — Alumbrado | 10.12.24.50 | 203.0.113.66; dominio traviesos-c2.lat en el código | Tráfico TCP saliente permitido por el firewall hacia esa IP en puerto 443 |

El puerto de destino es compatible con la solicitud HTTPS declarada. El registro ALLOW demuestra el permiso registrado para tráfico saliente, pero no acredita una sesión TLS completada, el resultado de la petición HTTP POST ni la recepción del nombre del equipo. El PID 5120 no puede atribuirse a PowerShell sin información adicional de procesos.

La coincidencia de dominio e IP se trata como una correlación de indicadores dentro del CTF, no como prueba de infraestructura maliciosa real.

## 9. Aplicación en el mundo real: recomendaciones Blue Team

### Detección e investigación

- Supervisar la creación, modificación y ejecución de tareas programadas, especialmente cambios de privilegios y tareas ocultas no autorizadas.
- Correlacionar telemetría de procesos y comandos PowerShell con registros de tareas y servicios.
- Monitorizar cambios en configuraciones sensibles, conservando hashes, historial y cuentas asociadas.
- Centralizar registros de firewall, DNS y endpoints, normalizando sus timestamps a UTC.
- Detectar conexiones salientes inusuales, cambios de servicio y modificaciones de configuración próximas en el tiempo, considerando líneas base y falsos positivos.
- Correlacionar indicadores entre hosts sin atribuir automáticamente un mismo destino a un mismo operador.

### Contención, remediación y recuperación

| Fase | Acción recomendada |
|---|---|
| Preservación | Exportar y calcular hashes de tareas, configuración y registros relevantes |
| Contención | Si se confirma un incidente real, restringir comunicaciones sospechosas y contener el host conforme al procedimiento de respuesta |
| Remediación | Verificar procedencia de tareas; retirar únicamente las confirmadas como maliciosas y restaurar configuraciones aprobadas |
| Recuperación | Validar operación normal, consumo y control de iluminación; revisar accesos privilegiados y monitorizar recurrencias |

En un sistema de control físico real, las acciones de contención y reinicio deben coordinarse con los responsables operativos para evitar impactos de seguridad o disponibilidad. Estas recomendaciones no se ejecutaron sobre sistemas productivos.

## 10. Registro de aprendizaje y áreas de mejora

| Competencia | Desempeño observado | Refuerzo recomendado |
|---|---|---|
| Preservación inicial | Registró el SHA-256 del ZIP antes del análisis de contenido | Verificar el hash al finalizar y calcular hashes individuales |
| Discriminación de eventos | Identificó SERVICIO como categoría de interés | Establecer línea base y contrastar otros eventos poco frecuentes |
| Correlación temporal | Reconoció una relación plausible, sin afirmar causalidad | Separar evento observado, hipótesis y causa demostrada |
| Gestión de zonas horarias | Reconstruyó correctamente la hora local utilizada por la tarea | Practicar normalización UTC y desplazamientos horarios |
| Análisis PowerShell | Identificó la solicitud web y el reinicio; requirió guía para interpretar el resto | Practicar variables, tipos, filtros, conversiones y bucles |
| Transformaciones de datos | Identificó la clave y recuperó el patrón mediante análisis guiado | Reforzar diferencia entre Base64 y XOR |
| Correlación entre incidentes | Reconoció por cuenta propia la IP del día 12 en el firewall del día 13 | Incorporar contexto del dominio, tráfico y proceso; evitar atribuciones prematuras |

**Progreso respecto al día 12:** se preservó una referencia inicial de integridad, se distinguió con mayor rigor una correlación de una relación causal y se identificó espontáneamente un IOC compartido entre dos incidentes.

## 11. Limitaciones y conclusión

El documento se basa en salidas de PowerShell, el XML compartido como texto y las capturas de evidencia registradas durante la sesión. No se recibió el ZIP original para una validación independiente; no se verificaron todos los artefactos ni sus hashes individuales. No se dispone de registros de creación efectiva de tarea, autenticación, ejecución de procesos, respuestas HTTP ni telemetría EDR. El comportamiento físico de cada zona tampoco fue validado directamente.

A pesar de estas limitaciones, la correlación entre tareas programadas, bitácora, configuración y firewall permitió construir una hipótesis respaldada por varias fuentes, recuperar el patrón oculto sin ejecutar el comando original y relacionar ambos retos mediante un indicador compartido.

La plataforma confirmó la resolución. El aporte principal fue aplicar una metodología Blue Team basada en preservación, análisis estático, reconstrucción temporal, correlación de evidencias y conclusiones proporcionales a los hallazgos.

**Nota de publicación:** documentación orientada al aprendizaje y al eventual portafolio profesional. Revisar las reglas del evento antes de publicar. Mantener soluciones completas, flags, piezas narrativas y datos de recuperación en un registro privado.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
