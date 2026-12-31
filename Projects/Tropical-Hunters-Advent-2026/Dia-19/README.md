# Día 19 — Llave ajena

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 19/24 |
| Categoría | Forense de Linux / Persistencia (systemd) |
| Dificultad | Media |
| Puntuación | 200 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: análisis forense de un respaldo parcial de Linux, correlación de accesos SSH, identificación de persistencia mediante systemd y recuperación de una configuración y una nota cifrada en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 22 de diciembre de 2026 |
| Categoría de análisis | Forense de Linux / respuesta a incidentes / análisis de persistencia |
| Dificultad y autor oficial del reto | No verificados |
| Evidencia original | `servidor_reparto.tar.gz` |
| Entorno de análisis | Windows, PowerShell 5.1, tar y Python |
| Resultado histórico | Resuelto; flag aceptada por la plataforma |

## 1. Resumen ejecutivo

Se investigó un respaldo parcial de un servidor Linux que, según el escenario del reto, presentaba actividad periódica no esperada desde la desaparición de Santa. El objetivo consistía en identificar el acceso inicial observado, determinar cómo se mantenía la ejecución recurrente y recuperar información escondida dentro de los artefactos del sistema.

El análisis comenzó con el registro del SHA-256, tamaño y firma del respaldo. El inventario del TAR reveló registros de sistema, entradas de llaves SSH, un archivo de usuarios, un script con permisos de ejecución, una unidad de servicio, un temporizador systemd y una tarea cron.

El registro de sistema mostró una autenticación SSH exitosa para la cuenta de reparto, procedente de una dirección IP previamente observada en los días 12 y 13 del CTF. Un segundo después se registró el inicio de un servicio y una actualización de configuración, seguida de otro mensaje diez minutos más tarde.

La inspección estática del servicio, temporizador y script permitió explicar esta actividad recurrente. El script contenía una configuración codificada en Base64 y comprimida con GZIP. Se reprodujeron exclusivamente las operaciones de recuperación de datos en Python, sin ejecutar el script original ni establecer conexiones de red.

La configuración recuperada contenía parámetros asociados a un servidor C2, así como una segunda nota codificada y cifrada mediante XOR repetitivo. La pista proporcionada permitió identificar una clave candidata a partir del comentario de una entrada SSH. Se recuperó la nota, la plataforma aceptó la flag y se registraron los hashes de las dos evidencias derivadas. El SHA-256 del respaldo original permaneció idéntico entre la medición inicial y la final.

Se identificó un mecanismo de ejecución recurrente compatible con persistencia en el escenario. No se obtuvo evidencia suficiente para demostrar una escalada de privilegios, atribuir la instalación a una persona concreta, identificar la llave exacta utilizada durante la autenticación o confirmar exfiltración efectiva.

## 2. Objetivos

- Registrar referencias de integridad del respaldo antes y después del análisis.
- Identificar el formato de compresión e inventariar sus archivos sin extraerlos al sistema.
- Interpretar propietarios y permisos POSIX registrados en el TAR.
- Construir una línea temporal a partir del registro de sistema.
- Correlacionar direcciones IP y otros indicadores con los retos anteriores.
- Diferenciar autenticación exitosa, acceso no autorizado, ejecución privilegiada y escalada de privilegios.
- Analizar mecanismos de ejecución periódica mediante systemd y cron.
- Recuperar la configuración y una nota mediante análisis estático, decodificación, descompresión y XOR.
- Conservar las evidencias derivadas, validar los resultados y documentar las limitaciones de la investigación.

## 3. Preservación e inventario de evidencias

Antes de inspeccionar el contenido se calcularon el SHA-256 y el tamaño del archivo original y se consultó su cabecera hexadecimal.

```powershell
Get-FileHash .\servidor_reparto.tar.gz -Algorithm SHA256
Get-Item .\servidor_reparto.tar.gz | Select-Object Name, Length
Format-Hex .\servidor_reparto.tar.gz | Select-Object -First 4
```

| Parámetro | Resultado |
|---|---|
| Archivo | servidor_reparto.tar.gz |
| Tamaño | 1.397 bytes |
| Firma inicial | 1F 8B 08 |
| Formato exterior | GZIP, método DEFLATE |
| Contenido interior | Archivo TAR con siete entradas de archivos |

**SHA-256 del respaldo original, inicial y final:**

```text
ECE9AE993EE149B826B0E808A1297973F5124AA1AE1D6F8E1196AF90AABD4790
```

Se utilizó la lista detallada del archivo comprimido sin efectuar una extracción general:

```powershell
tar -tvzf .\servidor_reparto.tar.gz
```

| Ruta relativa al directorio servidor_reparto | Tamaño (bytes) | Permisos registrados |
|---|---:|---|
| etc/passwd | 91 | -rw-r--r-- (0644) |
| home/reparto/.ssh/authorized_keys | 199 | -rw------- (0600) |
| usr/local/sbin/rutas-sync.sh | 790 | -rwxr-xr-x (0755) |
| etc/systemd/system/rutas-sync.service | 118 | -rw-r--r-- (0644) |
| etc/systemd/system/rutas-sync.timer | 158 | -rw-r--r-- (0644) |
| var/spool/cron/crontabs/reparto | 73 | -rw------- (0600) |
| var/log/syslog | 300 | -rw-r----- (0640) |

La lista del TAR mostraba propietario y grupo root para las siete entradas, así como fechas de archivo del 1 de diciembre de 2025. Estos valores describen los metadatos almacenados en el respaldo; no demuestran por sí mismos cómo estaban configurados todos los archivos en el sistema original. Tampoco permiten fechar con certeza los eventos de syslog, que no incluyen año.

El análisis de archivos individuales se realizó mediante la opción de tar que envía el contenido a la salida estándar, y posteriormente mediante lectura de miembros específicos con el módulo tarfile de Python. No se instaló la configuración recuperada, no se ejecutó el script original ni se modificaron las unidades systemd del servidor.

| Evidencia derivada | Finalidad |
|---|---|
| analizar_config.py | Recuperación local de la configuración a partir del respaldo |
| beacon_recuperado.conf | Configuración descomprimida, 510 bytes |
| recuperar_nota.py | Transformación local de la nota reservada mediante Base64 y XOR |
| nota_recuperada.txt | Mensaje recuperado |
| Capturas de PowerShell | Inventario, metadatos, logs, análisis y hashes |
| Captura de plataforma | Confirmación visual de aceptación de la flag |

El SHA-256 del respaldo obtenido al finalizar coincide exactamente con la referencia inicial. Esto comprueba que su contenido no cambió entre ambas mediciones, pero no acredita una cadena de custodia forense completa ni una referencia oficial de distribución.

![Huella, formato e inventario inicial del respaldo de Linux.](capturas/Dia-19-02.webp)

*Huella, formato e inventario inicial del respaldo de Linux.*

## 4. Análisis inicial: permisos e hipótesis

Identifiqué de forma autónoma que el script tenía habilitado el bit de ejecución para las tres clases de permisos.

| Clase | Permiso observado | Valor octal |
|---|---|---:|
| Owner (u), propietario | rwx | 7 |
| Group (g), grupo asociado | r-x | 5 |
| Others (o), otros usuarios | r-x | 5 |

En notación octal, lectura (r), escritura (w) y ejecución (x) tienen valores 4, 2 y 1, respectivamente. Los permisos registrados correspondían a 0755. El guion inicial indicaba un archivo regular y en la lista no se observaban bits setuid o setgid en el script.

Un archivo propiedad de root que otros usuarios pueden ejecutar no se ejecuta necesariamente con la identidad de root. La identidad efectiva depende del proceso que inicia el archivo, de sus credenciales y de la configuración del sistema. Esta distinción fue particularmente importante para valorar la hipótesis de elevación de privilegios.

### Hipótesis de trabajo

| Hipótesis inicial | Evidencia prevista |
|---|---|
| Acceso no autorizado | Registros de autenticación y llaves SSH |
| Escalada de privilegios | Evidencias de sudo, cambios de UID, permisos especiales o creación no autorizada de servicios |
| Persistencia | Entradas de llaves adicionales y mecanismos de ejecución recurrente |
| Ejecución periódica | Temporizadores, cron y correlación con syslog |
| Exfiltración o comunicación C2 | Configuraciones, código de red, registros de conexiones y transferencias |

El análisis continuó con estas hipótesis abiertas, evitando convertir la mera presencia de artefactos en una afirmación de actividad maliciosa confirmada.

## 5. Análisis del acceso SSH y línea temporal

Se examinó el registro sin extraerlo al sistema:

```powershell
tar -xOzf .\servidor_reparto.tar.gz servidor_reparto/var/log/syslog
```

### Eventos observados

| Fecha y hora registrada | Fuente | Evento observado |
|---|---|---|
| 1 de diciembre, 23:05:11 | sshd[2041] | Autenticación exitosa mediante llave pública ED25519 para reparto desde 203.0.113.66, puerto de origen 51022 |
| 1 de diciembre, 23:05:12 | systemd[1] | Inicio del servicio de sincronización de rutas de reparto |
| 1 de diciembre, 23:05:12 | rutas-sync | Mensaje de configuración actualizada |
| 1 de diciembre, 23:15:12 | rutas-sync | Repetición del mensaje de configuración actualizada |

Los registros no contienen año ni zona horaria. Las horas se conservan tal como aparecen, sin convertirlas automáticamente a UTC ni asociarlas a los registros de otros días del CTF como si pertenecieran a una misma cronología verificable.

La separación entre el acceso SSH y el inicio del servicio es de un segundo. Los dos mensajes de actualización están separados por 600 segundos. Relacioné correctamente estos eventos con la descripción del reto.

Esta proximidad temporal no demuestra por sí sola que la sesión SSH originara la instalación o ejecución del servicio. Para establecer la causalidad serían necesarios registros de procesos, comandos, cambios de archivos u otras fuentes adicionales.

### Identificación de usuarios y llaves

La entrada de passwd correspondiente a root mostraba UID 0 y GID 0. La cuenta reparto tenía UID 1000 y GID 1000, directorio personal /home/reparto y shell /bin/bash.

El archivo authorized_keys contenía dos entradas etiquetadas como ED25519:

- Una con comentario asociado a la cuenta de reparto y al taller.
- Otra con comentario asociado a un nombre de personaje y a un host distinto, relevante para la investigación.

Los comentarios de llaves públicas son etiquetas informativas. No prueban posesión de una llave privada, identidad del operador ni autorización de la entrada. Las cadenas del laboratorio presentaban contenido que parecía sintético; no se verificó su estructura criptográfica con una herramienta de SSH.

El registro de autenticación no mostraba una huella digital completa que permitiera distinguir cuál entrada se utilizó. Por ello, la presencia de una segunda llave y la correlación con la IP constituyen indicios de persistencia mediante acceso SSH, pero no demuestran de manera independiente que se modificó authorized_keys ni que se utilizó específicamente dicha llave.

![Consulta de registros SSH y eventos del sistema para correlación temporal.](capturas/Dia-19-03.webp)

*Consulta de registros SSH y eventos del sistema para correlación temporal.*

## 6. Persistencia y ejecución periódica: systemd frente a cron

Se inspeccionaron las unidades rutas-sync.service y rutas-sync.timer en el respaldo.

### Servicio systemd

| Directiva observada | Interpretación |
|---|---|
| Type=oneshot | Servicio orientado a ejecutar una tarea que finaliza |
| ExecStart | Identifica directamente el script rutas-sync.sh ubicado en /usr/local/sbin/ |
| User | No aparece configurado en la unidad disponible |

El archivo de unidad no indica la ejecución de un programa genérico contenido en un directorio: ExecStart apunta al script concreto. El permiso de ejecución registrado es coherente con esa finalidad.

La documentación de systemd establece que las unidades gestionadas por el administrador de servicios del sistema utilizan root por defecto si no se especifica otra identidad. La ubicación de la unidad y la referencia a systemd[1] en syslog respaldan la hipótesis de ejecución bajo ese contexto, con la salvedad de que podrían existir configuraciones adicionales no incluidas en el respaldo.

No se obtuvo información del UID efectivo del proceso durante la ejecución. Tampoco se demostró cómo una sesión de la cuenta reparto, con UID 1000, habría adquirido permisos para crear o modificar una unidad de sistema. Por tanto, se documenta un contexto de ejecución privilegiada esperado según la configuración observada, no una escalada de privilegios comprobada.

### Temporizador systemd

| Directiva observada | Interpretación |
|---|---|
| OnBootSec | Intervalo inicial de dos minutos con respecto al arranque |
| OnUnitActiveSec | Intervalo de diez minutos con respecto a la última activación de la unidad asociada |
| Unit | Unidad rutas-sync.service |
| WantedBy | Asociación con timers.target cuando la unidad se habilita |

La secuencia temporal configurada coincide con la separación de diez minutos entre los mensajes de syslog. No debe interpretarse como una garantía de precisión absoluta para toda ejecución futura: systemd utiliza temporizadores y márgenes de precisión configurables. Además, la sección Install describe cómo se vincularía el temporizador al habilitarse; su mera presencia no acredita que exista un enlace de habilitación persistente tras un reinicio.

El registro evidencia el inicio del servicio y la actividad recurrente observada. La configuración del temporizador proporciona una explicación consistente, aunque el respaldo no incluye un registro independiente de cada disparo del temporizador ni su estado efectivo de habilitación.

### Tarea cron

La tarea programada de la cuenta reparto contenía la expresión `0 6 * * *` y apuntaba a un script de revisión de inventario.

Esta expresión corresponde a una programación diaria a las 06:00 según la configuración horaria del sistema. No coincide con el intervalo de diez minutos bajo investigación. El script referenciado no se encontraba en el respaldo y no se recuperaron registros de su ejecución.

La tarea se conservó como evidencia contextual sin atribuirle automáticamente una finalidad maliciosa.

### Correlación de mecanismos

El flujo de ejecución esperado según la configuración identificada es el siguiente:

```text
Temporizador systemd
        |
        v
Servicio de sincronización
        |
        v
Script de sincronización
        |
        v
Escritura de configuración y mensaje en syslog
```

Esta relación entre los artefactos y los registros permite explicar la recurrencia observada. La creación o modificación de las unidades por un atacante y la persistencia efectiva después de reiniciar el sistema mantienen limitaciones de evidencia.

## 7. Análisis estático del script y recuperación de la configuración

El archivo rutas-sync.sh fue leído como texto, sin ejecutarlo. Contenía una cabecera de intérprete de shell y un comentario que atribuía su instalación a un personaje del escenario. Dicha atribución no se consideró prueba de autoría.

Se identificaron las operaciones siguientes:

1. Definición de una ruta de configuración bajo /etc/traviesos/.
2. Creación del directorio de configuración.
3. Lectura de un bloque textual delimitado mediante un here-document.
4. Decodificación Base64 del bloque.
5. Descompresión GZIP y escritura del resultado en el archivo beacon.conf.
6. Registro de un mensaje de actualización mediante logger.

En caso de ejecución exitosa, la redirección de salida crearía o sobrescribiría la configuración. El mensaje registrado por logger coincide con los mensajes observados en syslog. No se identificó, en el script disponible, una instrucción que estableciera directamente una conexión de red, transmitiera datos o ejecutara un proceso de comunicación C2.

Se reprodujeron únicamente las transformaciones de datos en un entorno local con Python, utilizando lectura directa del miembro del TAR:

| Etapa | Resultado |
|---|---|
| Extracción del bloque textual | Datos en Base64 |
| Decodificación Base64 con validación | 414 bytes |
| Identificación de la firma | 1F 8B 08 (GZIP / DEFLATE) |
| Descompresión GZIP | 510 bytes |
| Guardado | beacon_recuperado.conf |

Reconocí de manera autónoma la probable codificación Base64 y, posteriormente, identifiqué correctamente la firma GZIP de los bytes decodificados. La recuperación se efectuó por etapas para evitar confundir codificación, compresión y cifrado.

**SHA-256 de beacon_recuperado.conf:**

```text
FE7938CBF534091D5EB4948022BD04CCC3A020C5BDDF3AC11F5AA2341F19AD85
```

La configuración contenía parámetros de servidor C2, una dirección IP, un intervalo de 600 segundos y una zona regional. Los nombres, direcciones e intervalo eran coherentes con los indicadores previamente observados y con la periodicidad investigada.

El archivo recuperado se guardó de forma independiente mediante creación exclusiva (modo xb), evitando una sobrescritura accidental. Su contenido no se instaló en el sistema ni se utilizó para contactar con el destino indicado.

## 8. Correlación, recuperación de la nota y validación de hallazgos

### Indicadores de compromiso del escenario

| Indicador | Contexto |
|---|---|
| 203.0.113.66 | Origen registrado de la autenticación SSH en el día 19 y dirección presente en la configuración recuperada |
| traviesos-c2.lat | Host configurado en la configuración recuperada del reto |
| x.traviesos-c2.lat | Subdominio consultado en la investigación DNS del día 12 |
| rutas-sync.service y rutas-sync.timer | Unidades de systemd asociadas a la ejecución periódica |
| rutas-sync.sh | Script asociado a la reconstrucción de la configuración |
| /etc/traviesos/beacon.conf | Ruta de destino declarada por el script |
| Intervalo de 600 segundos | Coincidencia entre configuración y actividad registrada |

La dirección IP ya aparecía en las investigaciones de los días 12 y 13. En el día 12, el DNS asociaba un subdominio del escenario con dicha dirección. En el día 13, la misma IP figuraba como destino de tráfico TCP permitido en el registro del firewall.

El día 19 la dirección aparece como origen de una autenticación SSH y como parámetro de configuración. Estas apariciones constituyen una correlación narrativa y técnica dentro del CTF, pero no establecen que exista una infraestructura real de ataque ni que todos los eventos correspondan al mismo proceso. Tampoco se efectuó resolución DNS activa, conexión o verificación de disponibilidad de los destinos.

### Recuperación de la nota reservada

Dentro de la configuración se identificó un segundo bloque, acompañado de una pista que describía una combinación de Base64 y XOR. Una de las etiquetas informativas del archivo de llaves SSH contenía el texto necesario para deducir una clave candidata.

Identifiqué el nombre del host, aunque la línea aparecía dividida por el ajuste visual de PowerShell y fue necesario revisar sus dos caracteres finales con orientación. No se utilizó material de llave privada ni se intentó autenticar contra ningún sistema.

El script de recuperación aplicó las siguientes transformaciones de datos:

- Lectura de la nota desde la configuración derivada.
- Decodificación Base64 con validación.
- Aplicación de XOR con una clave repetitiva inferida a partir de la pista.
- Guardado de la salida en una nueva evidencia mediante creación exclusiva.
- Cálculo del SHA-256 y visualización del contenido legible.

La salida recuperada incluía una nota coherente con la narrativa del reto y permitió obtener la flag. La plataforma mostró explícitamente que la flag era correcta. La clave, la nota literal, la flag y la pieza del rompecabezas se omiten en este informe.

**SHA-256 de nota_recuperada.txt:**

```text
4BDAB4DDC71792B4E6A01EF0AFEA79935CA115866E9E651E35C46FE0E94BBF86
```

### Validación final

Se volvieron a calcular los hashes de las tres evidencias:

```powershell
Get-FileHash .\servidor_reparto.tar.gz, .\beacon_recuperado.conf, .\nota_recuperada.txt -Algorithm SHA256 | Format-List Path, Hash
```

| Comprobación | Resultado |
|---|---|
| Integridad del respaldo original | PASS: SHA-256 inicial y final idénticos |
| Firma del respaldo | GZIP identificada |
| Inventario de artefactos | Siete archivos observados |
| Acceso SSH mediante llave pública | Confirmado en syslog |
| Correlación temporal | Mensajes separados por 600 segundos |
| Mecanismo de ejecución recurrente | Configuración systemd identificada y consistente con los registros |
| Configuración recuperada | 510 bytes; SHA-256 inicial y final coincidentes |
| Nota recuperada | Legible; SHA-256 registrado al cierre |
| Flag | Aceptada por la plataforma |
| Pieza narrativa | Conservada de forma privada |

### Estado final de las hipótesis

| Hipótesis | Evaluación |
|---|---|
| Autenticación SSH exitosa | Confirmada por el registro |
| Acceso no autorizado | Sospecha fundada en el contexto del CTF; no se dispone de una línea base de autorizaciones |
| Persistencia mediante una llave SSH adicional | Compatible con las evidencias; no se probó su incorporación no autorizada ni su uso concreto |
| Ejecución periódica mediante systemd | Configuración y eventos compatibles; recurrencia de diez minutos observada |
| Ejecución de sistema privilegiada | Esperada por defecto bajo la configuración observada; UID efectivo no registrado |
| Escalada de privilegios del usuario reparto | No demostrada |
| Configuración C2 | Recuperada y correlacionada con los indicadores |
| Comunicación efectiva con el C2 o exfiltración | No demostrada en las evidencias disponibles |
| Identidad real del autor | No demostrada |

## 9. Aplicación defensiva y correspondencia con MITRE ATT&CK

Este tipo de investigación resulta aplicable a incidentes de Linux en los que se sospecha abuso de credenciales, incorporación de llaves públicas, servicios de sistema alterados o tareas programadas no autorizadas.

### Correspondencia analítica con ATT&CK

| Técnica | Correspondencia con el caso | Confianza y alcance |
|---|---|---|
| [T1098.004 — SSH Authorized Keys](https://attack.mitre.org/techniques/T1098/004/) | Entrada SSH adicional compatible con acceso persistente | Hipótesis; se desconoce el estado previo, la autorización y la huella utilizada |
| [T1543.002 — Systemd Service](https://attack.mitre.org/techniques/T1543/002/) | Unidad de servicio asociada al script de sincronización | Artefacto identificado; no se demostró el momento ni la identidad de su creación o modificación |
| [T1053.006 — Systemd Timers](https://attack.mitre.org/techniques/T1053/006/) | Temporizador de ejecución periódica | Alta compatibilidad con la configuración y la recurrencia observada |

El mapeo describe técnicas compatibles con la evidencia. No equivale a una atribución formal, ni acredita por sí solo todas las tácticas asociadas a cada técnica. No se asigna una técnica de exfiltración confirmada ni se clasifica el acceso inicial como abuso demostrado de una cuenta válida sin evidencia adicional.

### Recomendaciones Blue Team

| Área | Medida defensiva |
|---|---|
| Acceso SSH | Mantener un inventario de llaves autorizadas, revisar adiciones no justificadas y centralizar registros de autenticación con huellas de llaves |
| Identidad y privilegios | Aplicar mínimo privilegio, registrar actividades administrativas y revisar cambios en roles y permisos |
| Systemd | Establecer una línea base de unidades, temporizadores, configuraciones adicionales y cambios en directorios de servicios |
| Cron | Inventariar tareas programadas y comparar periódicamente contra configuraciones autorizadas |
| Integridad | Auditar cambios en scripts, unidades y archivos de configuración relevantes; conservar referencias confiables de integridad |
| Red | Correlacionar autenticaciones, logs DNS, firewall, procesos y flujos salientes para investigar comunicación o transferencia de datos |
| Datos ocultos | Analizar estáticamente bloques codificados o comprimidos en scripts desconocidos, sin ejecutarlos |
| Respuesta a incidentes | Preservar evidencias, aislar sistemas según el impacto y autorización, revocar accesos comprometidos y restaurar desde configuraciones confiables tras analizar el alcance |

Las acciones de contención o remediación deben realizarse de manera autorizada y conforme a un plan de respuesta. En este laboratorio no se actuó sobre un servidor real.

## 10. Aprendizajes, evolución y áreas de mejora

### Aportes propios

- Formuló hipótesis iniciales de acceso no autorizado, elevación de privilegios y persistencia sin presentarlas como conclusiones.
- Identificó el archivo con permisos de ejecución para las tres clases de usuarios.
- Relacionó las actualizaciones de configuración en syslog con la actividad periódica descrita.
- Reconoció al personaje recurrente en el comentario del script, manteniendo la distinción entre etiqueta y atribución verificable.
- Reconoció Base64 antes de utilizar el script de recuperación.
- Identificó correctamente la firma hexadecimal GZIP tras la decodificación.
- Localizó el comentario SSH del cual se obtenía el nombre de host utilizado en la nota.
- Ejecutó las herramientas guiadas, verificó la aceptación de la flag y registró los hashes finales.

La interpretación de las unidades systemd, la confirmación del host completo y la implementación de los scripts Python se realizaron con asistencia de Nexo. No se atribuye al autor la creación autónoma de las herramientas ni el dominio completo de todas las técnicas analizadas.

### Registro de áreas de mejora

| Concepto | Situación observada | Refuerzo recomendado |
|---|---|---|
| Permisos POSIX | Reconoció el bit de ejecución, pero confundió la clase Others con usuarios invitados | Practicar notación simbólica, octal, propietarios, grupos y bits especiales |
| Identidad efectiva | Preguntó por la ejecución del script y su contexto de privilegios | Diferenciar propietario de archivo, UID real, UID efectivo y usuario de servicio |
| Systemd | Requirió orientación para interpretar ExecStart, servicio y temporizador | Analizar unidades de ejemplo, estados de activación, dependencias y configuraciones adicionales en una máquina propia |
| Escalada de privilegios | Se planteó como hipótesis inicial; la evidencia solo permite inferir un contexto privilegiado | Practicar separación entre acceso, ejecución privilegiada y cambio no autorizado de privilegios |
| Python y PowerShell | Pegó código Python directamente en PowerShell, generando errores de intérprete y sintaxis | Crear primero el archivo .py y ejecutarlo con Python; reconocer los indicadores de cada consola |
| Lectura de datos en consola | El ajuste de línea ocultó el final del comentario SSH | Usar salidas completas, guardar registros en archivos y revisar líneas largas antes de copiar identificadores |
| Criptografía aplicada | Reconoció las capas Base64 y GZIP, y recuperó XOR con asistencia | Practicar la identificación independiente de codificación, compresión y cifrado, y la verificación de salidas |
| Interpretación de registros | Correlacionó temporalmente los eventos | Profundizar en la diferencia entre correlación y causalidad, año, zona horaria y evidencia negativa |

El error de intérprete se corrigió creando el script en el Bloc de notas y ejecutándolo posteriormente mediante Python. Es un área recurrente que se conserva en el registro de aprendizaje, sin impedir que la investigación avanzara correctamente.

### Evolución observada

En este reto reconocí con mayor rapidez los patrones de permisos, Base64 y archivos comprimidos. También apliqué conocimientos previamente adquiridos sobre correlación de indicadores, conservación de hashes y transformación de datos mediante XOR.

La competencia principal no consiste únicamente en encontrar un mensaje oculto, sino en integrar varias fuentes y clasificar el grado de certeza de cada conclusión.

## 11. Limitaciones y conclusión

### Limitaciones

- No se recibió una imagen completa del disco ni los archivos binarios para verificación independiente. El análisis documentado se sustenta en las salidas y capturas registradas durante la sesión.
- No se dispone de un SHA-256 oficial de distribución del respaldo ni de una cadena de custodia completa.
- Las fechas registradas en el TAR y las horas de syslog no permiten reconstruir un año, zona horaria o cronología absoluta con certeza.
- No se obtuvo la huella digital de la llave utilizada durante la autenticación, ni una línea base de llaves autorizadas.
- No se dispone de registros de creación de unidades, ejecución de sudo, identidad efectiva del proceso ni evidencia suficiente del procedimiento de escalada de privilegios.
- El estado de habilitación del temporizador y su persistencia tras reinicio no se verificaron directamente.
- No se analizaron conexiones de red reales ni transferencias de datos; una configuración C2 no demuestra comunicación o exfiltración.
- No se reproduce el material completo de recuperación, la clave XOR, las entradas SSH completas, la flag ni la pieza narrativa.

### Conclusión

Se identificó una autenticación SSH mediante llave pública asociada a una IP previamente observada en el CTF. El análisis del respaldo reveló un servicio y un temporizador systemd cuya configuración explicaba los mensajes recurrentes registrados en syslog. Mediante análisis estático se recuperaron una configuración y una nota reservada, conservando el respaldo original y registrando SHA-256 de los tres archivos.

La aceptación de la flag confirmó la resolución del reto. El caso fortaleció las habilidades de investigación de Linux y respuesta a incidentes, particularmente la interpretación de permisos, el análisis de tareas programadas, la correlación de indicadores y la distinción entre hechos, inferencias y actividades no demostradas.

### Referencias técnicas consultadas

- [systemd.service — documentación oficial](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [systemd.timer — documentación oficial](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)
- [systemd.exec — documentación oficial](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- MITRE ATT&CK Enterprise: [SSH Authorized Keys](https://attack.mitre.org/techniques/T1098/004/), [Systemd Service](https://attack.mitre.org/techniques/T1543/002/) y [Systemd Timers](https://attack.mitre.org/techniques/T1053/006/).

Las referencias apoyan la interpretación técnica de los mecanismos y el mapeo defensivo. La evidencia particular del caso procede de las capturas del laboratorio.

---

*Documento elaborado para el registro de aprendizaje y el portafolio técnico de Fabián Fallas Mena. Ejercicio realizado en un entorno CTF autorizado; no se publican secretos ni soluciones completas.*

---

## Nota sobre evidencias omitidas

Se omite nota_recuperada.txt: el texto descifrado contiene la flag.

## Código de análisis local

- [`analizar_config.py`](scripts/analizar_config.py)

Los scripts requieren las evidencias autorizadas originales y pueden generar resultados locales que no deben publicarse. Consulta [la guía de scripts](../docs/SCRIPTS.md).

**Material privado:** El script de recuperación de la nota se mantiene en el archivo privado porque contiene material de clave del reto.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
