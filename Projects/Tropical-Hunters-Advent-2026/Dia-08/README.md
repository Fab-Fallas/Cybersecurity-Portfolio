# Día 08 — Regalo dentro de regalo

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 08/24 |
| Categoría | Digital Forensics / Password Security |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

- **Identificador del caso:** TH-008

- **Nombre:** Regalo dentro de regalo.

- **Categoría:** Digital Forensics / Password Security.

- **Evidencia:** caja_sospechosa.zip.

- **Herramientas:** Windows PowerShell, TAR y 7-Zip.

- **Estado:** Resuelto y validado.

- **Integridad de la evidencia:** PASS.

## 2. Objetivo de la investigación

Analizar un archivo comprimido de procedencia desconocida, identificar
sus estructuras internas, recuperar el contenido de las capas anidadas,
acceder a los archivos protegidos mediante contraseña y determinar la
información relacionada con los planes de Los Traviesos.

## 3. Identificación y preservación de la evidencia

| **Parámetro**           | **Valor**                          |
|-------------------------|------------------------------------|
| Archivo original        | caja_sospechosa.zip                |
| Tamaño                  | 1.574 bytes                        |
| Algoritmo de integridad | SHA256                             |
| Método de análisis      | Inspección y extracción controlada |

**SHA256 inicial:**

4502E223661573F772320F70BF82EEEA38B383FB73A212EE0D005E60FD2EA78D

Se estableció un directorio de trabajo independiente denominado
analisis, con subdirectorios destinados a las diferentes etapas de
extracción.

La evidencia original permaneció intacta durante la investigación.

![Identificación de tamaño y SHA-256 del contenedor ZIP.](capturas/Dia-08-02.webp)

*Identificación de tamaño y SHA-256 del contenedor ZIP.*

## 4. Hipótesis iniciales

A partir del enunciado se plantearon las siguientes hipótesis:

- Existencia de archivos comprimidos anidados.

- Utilización de diferentes formatos de compresión.

- Ocultamiento de formatos mediante la eliminación de extensiones.

- Protección de las últimas capas mediante contraseñas.

- Presencia de información relacionada con una ruta logística.

No se identificaron inicialmente indicadores suficientes para confirmar
la existencia de un ataque informático.

## 5. Inspección inicial

Se utilizaron los siguientes comandos para listar el contenido sin
extraerlo:

```powershell
tar -tf .\caja_sospechosa.zip

tar -tvf .\caja_sospechosa.zip
```

Se identificó un archivo denominado regalo, sin extensión, con un tamaño
de 1.459 bytes y permisos reportados como -rw-rw-r--.

La ausencia de permisos de ejecución no se consideró una garantía de
seguridad.

Se contemplaron riesgos asociados a archivos comprimidos desconocidos,
incluyendo ZIP Bomb, Zip Slip y contenido potencialmente malicioso.

![Listado del contenido del contenedor sin ejecutar sus elementos.](capturas/Dia-08-03.webp)

*Listado del contenido del contenedor sin ejecutar sus elementos.*

## 6. Identificación de formatos mediante Magic Bytes

```powershell
Se utilizó Format-Hex para inspeccionar las cabeceras binarias de los
archivos.
```

| **Formato** | **Firma hexadecimal** |
|-------------|-----------------------|
| ZIP         | 50 4B 03 04           |
| GZIP        | 1F 8B                 |
| BZIP2       | 42 5A 68              |

### 6.1 Análisis de regalo

El archivo presentó la siguiente cabecera:

1F 8B 08 00 00 00 00 00 02 0A

Se identificó como GZIP utilizando el método de compresión DEFLATE.

Los últimos cuatro bytes fueron:

00 28 00 00

Interpretados mediante Little Endian:

0x00002800 = 10.240 bytes.

| **Parámetro**                  | **Resultado** |
|--------------------------------|---------------|
| Tamaño comprimido              | 1.459 bytes   |
| Tamaño descomprimido declarado | 10.240 bytes  |
| Relación de compresión         | 7,02:1        |
| Reducción de tamaño            | 85,75 %       |

El tamaño declarado permitió formular la hipótesis de que el contenido
correspondía a un archivo TAR, debido a su alineación en bloques de 512
bytes.

La hipótesis fue corroborada mediante el listado del contenido
utilizando TAR.

### 6.2 Análisis de lazo

Dentro del TAR se identificó un archivo denominado lazo, de 1.322 bytes.

Su firma hexadecimal fue:

42 5A 68 39

La representación ASCII BZh9 permitió identificar el formato BZIP2, con
un tamaño de bloque de compresión de 900.000 bytes.

El contenido correspondía a otro archivo TAR.

## 7. Reconstrucción de las capas

| **Nivel** | **Formato** | **Archivo o contenido** |
|-----------|-------------|-------------------------|
| 1         | ZIP         | caja_sospechosa.zip     |
| 2         | GZIP        | regalo                  |
| 3         | TAR         | Contenedor intermedio   |
| 4         | BZIP2       | lazo                    |
| 5         | TAR         | nota.txt y caja_a.zip   |
| 6         | ZIP cifrado | renos.txt y caja_b.zip  |
| 7         | ZIP cifrado | premio.txt              |
| 8         | Texto plano | Evidencia final         |

La identificación se realizó mediante firmas binarias e inspección de
contenido, independientemente de las extensiones de los archivos.

## 8. Análisis de metadatos

Durante la inspección se observaron fechas correspondientes al 31 de
diciembre de 1969.

Se planteó que dichas fechas podrían corresponder a marcas temporales
Unix de valor cero, interpretadas en la zona horaria UTC-6.

Unix Epoch:

- UTC: 01/01/1970 00:00:00.

- UTC-6: 31/12/1969 18:00:00.

Esta observación no constituye evidencia suficiente para confirmar una
manipulación deliberada de fechas.

## 9. Investigación de contraseñas

### 9.1 Identificación del patrón

El archivo nota.txt, de 237 bytes, contenía instrucciones relacionadas
con las contraseñas utilizadas.

Se identificaron las siguientes reglas:

- Utilizar nombres de renos.

- Mantener la primera letra en mayúscula.

- Añadir el sufijo numérico 2412.

- Utilizar inicialmente el nombre del reno cuya nariz alumbra.

Mediante deducción contextual se obtuvo la primera contraseña:

**Rodolfo2412**

La contraseña permitió acceder al contenido de caja_a.zip.

### 9.2 Construcción del diccionario personalizado

El archivo renos.txt, de 216 bytes, contenía una lista cerrada de nueve
nombres.

La nota indicaba que la siguiente caja utilizaba otro nombre de la
lista.

Se excluyó Rodolfo por haber sido utilizado en la capa anterior y se
generaron ocho candidatos mediante PowerShell.

```powershell
$renos = @(
    "Bromista",
    "Bailarín",
    "Pompón",
    "Juguetón",
    "Cometa",
    "Cupido",
    "Trueno",
    "Relámpago"
)

$diccionario = foreach ($reno in $renos) {
    $reno + "2412"
}

$diccionario | Set-Content -Path .\analisis\diccionario.txt -Encoding UTF8
```

Se conservaron las tildes y las mayúsculas originales.

## 10. Incidencia durante la extracción

Durante el primer intento de extracción de caja_b.zip se obtuvo un
archivo vacío.

**SHA256 del archivo obtenido:**

E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855

Este valor corresponde al SHA256 de un archivo de cero bytes.

| **Verificación** | **Primer intento** | **Segundo intento** |
|------------------|--------------------|---------------------|
| Tamaño esperado  | 382 bytes          | 382 bytes           |
| Tamaño obtenido  | 0 bytes            | 382 bytes           |
| Resultado        | FAIL               | PASS                |

Se realizó una segunda extracción en un directorio independiente
denominado reintento, conservando el resultado anterior.

La causa exacta del primer fallo no fue determinada.

La incidencia permitió demostrar la importancia de verificar el tamaño,
hash, estructura y resultado de las operaciones de extracción.

## 11. Confirmación del cifrado

La cabecera de caja_b.zip presentó los siguientes bytes:

50 4B 03 04 14 00 01 00 08 00

Se analizó el campo General Purpose Bit Flag, ubicado en los offsets
0x06 y 0x07.

Valor almacenado:

01 00

Interpretación Little Endian:

0x0001

Representación binaria:

0000000000000001

El bit 0 establecido en uno confirmó que la entrada correspondiente a
premio.txt estaba cifrada.

El método de compresión indicado fue DEFLATE.

## 12. Automatización de la comprobación de contraseñas

Se instaló 7-Zip mediante el gestor de paquetes Winget.

Se desarrolló un script en PowerShell para comprobar las contraseñas del
diccionario mediante la función de verificación de integridad de 7-Zip,
sin extraer archivos en cada intento.

```powershell
$7zip = "C:\Program Files\7-Zip\7z.exe"

$archivo = ".\analisis\reintento\caja_b.zip"

$diccionario = Get-Content \`
```

.\analisis\diccionario.txt -Encoding UTF8

```powershell
foreach ($clave in $diccionario) {
```

Write-Host "Probando: $clave"

```powershell
& $7zip t "-p$clave" $archivo 2\>&1 | Out-Null
```

if ($LASTEXITCODE -eq 0) {

Write-Host "Contraseña encontrada: $clave" \`

-ForegroundColor Green

break

```powershell
}

}
```

**Resultados**

| **Intento** | **Contraseña** | **Resultado** |
|-------------|----------------|---------------|
| 1           | Bromista2412   | No exitosa    |
| 2           | Bailarín2412   | No exitosa    |
| 3           | Pompón2412     | No exitosa    |
| 4           | Juguetón2412   | No exitosa    |
| 5           | Cometa2412     | PASS          |
| 6           | Cupido2412     | No probada    |
| 7           | Trueno2412     | No probada    |
| 8           | Relámpago2412  | No probada    |

**Contraseña recuperada: Cometa2412**

La instrucción break permitió finalizar el bucle después de encontrar la
contraseña correcta, evitando tres comprobaciones adicionales.

La técnica utilizada fue un ataque de diccionario dirigido dentro del
entorno autorizado del CTF.

No fue necesario romper el algoritmo criptográfico ni realizar una
búsqueda exhaustiva de combinaciones.

## 13. Recuperación de la evidencia final

Se extrajo el archivo premio.txt, cuyo tamaño declarado era de 411
bytes.

El contenido correspondía a un documento titulado:

MAPA DE RUTA — NOCHEBUENA (copia para Los Traviesos).

La ruta representada incluía:

- Polo Norte.

- Canadá.

- Estados Unidos.

- México, marcado como destino descartado.

- Una ubicación desconocida más al sur.

El documento incluía la siguiente pista:

«Más al sur, donde hace frío en el trópico».

El destino definitivo no pudo determinarse con la evidencia disponible.

## 14. Debilidades de seguridad identificadas

- Utilización de contraseñas predecibles.

- Reutilización de un patrón común.

- Sufijo numérico constante.

- Almacenamiento de pistas de contraseñas junto a archivos cifrados.

- Espacio de búsqueda reducido.

- Ocultamiento de formatos mediante ausencia de extensiones.

La eliminación de extensiones y la compresión anidada dificultan la
identificación superficial del contenido, pero no constituyen mecanismos
criptográficos de protección.

## 15. Resolución del desafío

**Flag:** TH{REDACTED}

**Pieza 08/24:** *(redactado)*

**Firma:** Los Traviesos.

**Validación en plataforma:** PASS.

## 16. Verificación final de integridad

Se calculó nuevamente el SHA256 de la evidencia original.

**SHA256 final:**

4502E223661573F772320F70BF82EEEA38B383FB73A212EE0D005E60FD2EA78D

| **Control**                         | **Resultado** |
|-------------------------------------|---------------|
| Coincidencia de hashes              | PASS          |
| Integridad de la evidencia original | PASS          |
| Recuperación de contraseñas         | PASS          |
| Recuperación de evidencia final     | PASS          |
| Validación de la flag               | PASS          |

La coincidencia de los hashes inicial y final confirma que no se
detectaron modificaciones en el contenido de la evidencia original.

## 17. Limitaciones

- No se determinó la causa exacta del primer fallo de extracción.

- No se identificó de manera concluyente el destino final de la ruta.

- No se confirmó una manipulación intencional de las marcas temporales.

- No se realizó un análisis exhaustivo de malware.

- No se determinó la identidad real del autor de los archivos.

- No se dispone de un registro completo de todos los hashes intermedios
  en este informe.

## 18. Conclusión

La investigación permitió identificar y analizar múltiples capas de
archivos comprimidos, reconocer formatos mediante firmas binarias,
confirmar la presencia de contenido cifrado y recuperar dos contraseñas
mediante técnicas de deducción contextual y automatización.

Se recuperó un documento relacionado con los planes de Los Traviesos,
incluyendo una ruta parcial, la flag y el fragmento correspondiente al
Día 8.

La evidencia original mantuvo su integridad durante todo el
procedimiento.

## 19. Competencias desarrolladas

- Preservación de evidencia digital.

- Análisis de archivos comprimidos.

- Identificación mediante Magic Bytes.

- Interpretación de cabeceras binarias.

- Compresión ZIP, GZIP y BZIP2.

- Estructuras TAR.

- Interpretación Little Endian.

- Unix Epoch.

- Identificación de indicadores de cifrado.

- Análisis de seguridad de contraseñas.

- Generación de diccionarios personalizados.

- Automatización mediante PowerShell.

- Concatenación de cadenas.

- Bucles foreach.

- Condiciones if.

- Control de flujo mediante break.

- Interpretación de códigos de salida.

- Integración de herramientas externas.

- Detección y corrección de errores.

- Documentación técnica de hallazgos.

**Estado final del caso: CLOSED — PASS.**

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
