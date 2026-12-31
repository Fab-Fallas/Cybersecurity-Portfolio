# Día 07 — La USB del establo

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 07/24 |
| Categoría | Digital Forensics / File Carving |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

- **Identificador del caso:** TH-007

- **Nombre:** La USB del establo

- **Categoría:** Digital Forensics

- **Evidencia:** usb_establo.img

- **Herramientas:** Autopsy 4.23.1 y Windows PowerShell.

- **Resultado técnico:** Recuperación exitosa del archivo eliminado.

## 2. Objetivo de la investigación

Analizar una imagen forense de una memoria USB utilizada por el personal
del establo, identificar archivos eliminados, recuperar información
relevante y determinar su posible relación con las actividades de Los
Traviesos.

## 3. Identificación y preservación de la evidencia

| **Parámetro**        | **Valor**        |
|----------------------|------------------|
| Archivo              | usb_establo.img  |
| Tamaño               | 16.777.216 bytes |
| Capacidad            | 16 MiB           |
| Sistema de archivos  | FAT16            |
| Etiqueta del volumen | ESTABLO          |

**SHA256 inicial:**

D7F83A7A16DB544C2632704B22C1C9FB196D4483F29B8A26616994B35F418D39

El análisis manual se realizó mediante operaciones de lectura sobre la
imagen original. El archivo recuperado se almacenó de forma
independiente.

![Huella y tamaño de la imagen de disco USB examinada.](capturas/Dia-07-02.webp)

*Huella y tamaño de la imagen de disco USB examinada.*

## 4. Análisis inicial mediante Autopsy

Se creó el caso TH2026-D07-USB-FORENSICS y se incorporó la imagen como
fuente de evidencia.

**Archivos activos identificados**

| **Archivo**       | **Tamaño**  | **Contenido**                          |
|-------------------|-------------|----------------------------------------|
| INVENT.CSV        | 170 bytes   | Inventario del establo                 |
| LEEME.TXT         | 275 bytes   | Instrucciones de utilización de la USB |
| FOTOS/RODOLFO.PNG | 5.292 bytes | Fotografía veterinaria                 |

Las instrucciones establecían que la memoria USB era de uso exclusivo
del personal encargado de los renos.

**Archivos eliminados identificados**

| **Archivo** | **Tamaño**   | **Fecha de modificación reportada** |
|-------------|--------------|-------------------------------------|
| _ISTA.TXT  | 108 bytes    | 01/12/2026 17:03:40                 |
| _OTA.PNG   | 29.768 bytes | 01/12/2026 22:51:08                 |

Las fechas se interpretaron utilizando la zona horaria UTC-6 configurada
durante el análisis.

El archivo de texto contenía referencias al abastecimiento de liquen y a
la revisión de la puerta trasera del establo.

El archivo PNG contenía un mensaje firmado por Los Traviesos, la flag
del desafío y el fragmento correspondiente al Día 7.

## 5. Análisis forense manual

Con el objetivo de corroborar los resultados de Autopsy, se desarrolló
un buscador de patrones hexadecimales mediante PowerShell.

### 5.1 Identificación del marcador de eliminación

En FAT16, el primer byte de una entrada corta de directorio eliminada se
sustituye por el valor hexadecimal E5.

Se construyó el siguiente patrón:

E5 4F 54 41 20 20 20 20 50 4E 47

El nombre original probable es NOTA.PNG. Sin embargo, no puede
confirmarse el primer carácter únicamente mediante esta entrada, debido
a que fue sobrescrito durante la eliminación.

### 5.2 Búsqueda mediante PowerShell

Se implementó un algoritmo basado en dos bucles anidados:

- El bucle exterior recorre las posiciones de la imagen.

- El bucle interior compara los bytes del patrón.

- Una variable booleana registra el estado de la coincidencia.

- La instrucción break interrumpe la comparación al detectar una
  diferencia.

**Resultado:**

- Offset decimal: 34976.

- Offset hexadecimal: 0x88A0.

- Coincidencia: 11 de 11 bytes.

### 5.3 Extracción de la entrada de directorio

Se extrajeron los 32 bytes correspondientes a la entrada FAT:

E5 4F 54 41 20 20 20 20

50 4E 47 20 00 00 64 B6

81 5D 81 5D 00 00 64 B6

81 5D 09 00 48 74 00 00

| **Campo**               | **Resultado**  |
|-------------------------|----------------|
| Marcador de eliminación | E5             |
| Atributo                | 0x20 — Archive |
| Clúster inicial         | 9              |
| Tamaño almacenado       | 48 74 00 00    |

El tamaño fue interpretado utilizando Little Endian:

0x00007448 = 29.768 bytes.

El resultado coincide exactamente con el tamaño reportado por Autopsy.

## 6. Análisis del sistema de archivos

Se realizó un volcado hexadecimal del sector de arranque para
interpretar el BIOS Parameter Block (BPB).

| **Parámetro**                | **Valor** |
|------------------------------|-----------|
| Bytes por sector             | 512       |
| Sectores por clúster         | 4         |
| Bytes por clúster            | 2.048     |
| Sectores reservados          | 4         |
| Número de tablas FAT         | 2         |
| Sectores por FAT             | 32        |
| Entradas del directorio raíz | 512       |
| Sectores totales             | 32.768    |
| Clústeres de datos           | 8.167     |

Los parámetros permitieron confirmar la clasificación del sistema de
archivos como FAT16.

**Distribución física**

| **Región**          | **Offset inicial** |
|---------------------|--------------------|
| Sectores reservados | 0                  |
| FAT 1               | 2.048              |
| FAT 2               | 18.432             |
| Directorio raíz     | 34.816             |
| Área de datos       | 51.200             |

La entrada eliminada se encuentra en la sexta posición del directorio
raíz, correspondiente al índice 5.

## 7. Recuperación manual del archivo

Se calculó la ubicación física del contenido mediante la fórmula:

Offset = Inicio del área de datos + (Clúster inicial − 2) × Tamaño del
clúster.

Offset = 51.200 + (9 − 2) × 2.048.

**Resultado: 65.536 bytes (0x10000).**

Se utilizó este desplazamiento para localizar y extraer los 29.768 bytes
del archivo eliminado.

La recuperación se realizó bajo la hipótesis de almacenamiento en
clústeres consecutivos.

Se establecieron como criterios de validación:

- Firma inicial PNG: 89 50 4E 47 0D 0A 1A 0A.

- Terminación IEND: 00 00 00 00 49 45 4E 44 AE 42 60 82.

- Apertura correcta del archivo recuperado.

- Correspondencia visual con el contenido identificado en Autopsy.

El usuario confirmó el resultado de la recuperación manual.

## 8. Indicadores y hallazgos

- Existencia de dos entradas de archivos eliminados.

- Presencia de contenido ajeno al uso autorizado de la memoria USB.

- Referencia a la puerta trasera del establo.

- Mensaje firmado por Los Traviesos.

- Recuperación de información eliminada mediante análisis directo del
  sistema FAT16.

## 9. Resolución del desafío

**Flag:** TH{REDACTED}

**Fragmento 07/24:** llegaron

**Firma:** Los Traviesos.

## 10. Limitaciones de la investigación

- No se puede confirmar el primer carácter de los nombres eliminados
  mediante sus entradas cortas.

- Las marcas temporales identificadas no demuestran por sí solas el
  momento exacto de eliminación.

- No existe evidencia suficiente para identificar al responsable de la
  eliminación.

- No se ha demostrado una transferencia de información hacia otro
  dispositivo o destino.

- La recuperación manual presupone continuidad física de los datos.

- Queda pendiente registrar explícitamente el hash SHA256 final y la
  aceptación de la flag en la plataforma.

## 11. Conclusión

La investigación permitió identificar y recuperar información eliminada
de una memoria USB con sistema de archivos FAT16.

Los resultados obtenidos mediante Autopsy fueron corroborados mediante
análisis hexadecimal, interpretación de estructuras internas del sistema
de archivos y recuperación manual utilizando PowerShell.

Se identificó un mensaje relacionado con Los Traviesos. No obstante, la
evidencia disponible no permite establecer una atribución definitiva ni
confirmar una exfiltración de información.

## 12. Competencias desarrolladas

- Preservación de evidencia digital.

- Análisis forense mediante Autopsy.

- File Recovery y File Carving.

- Interpretación de estructuras FAT16.

- Análisis del BIOS Parameter Block.

- Identificación de firmas de archivos.

- Recuperación manual de archivos eliminados.

- Programación mediante PowerShell.

- Bucles anidados y variables booleanas.

- Conversión hexadecimal a decimal.

- Interpretación Little Endian.

- Cálculo de offsets físicos.

- Corroboración independiente de resultados.

- Documentación técnica de hallazgos.

---

## Nota sobre evidencias omitidas

Se omite NOTA_recuperada.png y usb_establo.img: contienen la flag en texto plano / son demasiado pesados para el repositorio.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
