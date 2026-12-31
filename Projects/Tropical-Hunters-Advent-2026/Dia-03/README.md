# Día 03 — La juguetería clonada

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 03/24 |
| Categoría | Forensics / Tráfico HTTP |
| Dificultad | Muy fácil |
| Puntuación | 50 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

| **Campo**       | **Detalle**                      |
|-----------------|----------------------------------|
| Investigador    | Fabián Fallas Mena               |
| Dificultad      | Muy fácil                        |
| Puntuación      | 50 puntos                        |
| Entorno         | Windows — PowerShell             |
| Área de estudio | Análisis forense de tráfico HTTP |
| Evidencia       | visita_tienda.har                |
| Estado          | Resuelto                         |

## 2. Resumen ejecutivo

Se investigó una tienda fraudulenta que suplantaba la identidad del
Taller de Santa con el objetivo de obtener información financiera de sus
compradores.

Mediante el análisis estático de un archivo HAR, se identificaron dos
solicitudes POST que transmitían información financiera hacia servidores
diferentes.

La segunda solicitud utilizaba técnicas de ofuscación para dificultar la
interpretación de los datos transmitidos. Tras revertir dichas
transformaciones, se confirmó que contenía una copia de los datos
financieros de la compra de prueba.

El comportamiento observado es compatible con técnicas de Web Skimming y
exfiltración de información.

## 3. Objetivos de la investigación

- Preservar la integridad de la evidencia.

- Analizar las comunicaciones HTTP registradas.

- Identificar destinos sospechosos.

- Determinar qué información fue transmitida.

- Identificar y revertir las técnicas de ofuscación.

- Proponer medidas de respuesta al incidente.

## 4. Preservación de evidencias

Se calculó y almacenó el hash SHA-256 del archivo original antes de
comenzar el análisis.

```powershell
Get-FileHash .\visita_tienda.har -Algorithm SHA256 |

Out-File .\hash_inicial.txt
```

Al finalizar la investigación se calculó nuevamente el hash.

```powershell
Get-FileHash .\visita_tienda.har -Algorithm SHA256
```

**Resultado: PASS — Ambos hashes coincidieron según la comprobación del
investigador.**

No se detectaron modificaciones en el contenido de la evidencia entre
ambas mediciones.

## 5. Metodología de investigación

### 5.1 Inspección inicial

```powershell
Get-Content .\visita_tienda.har -TotalCount 30
```

Metadatos identificados:

- Formato HAR 1.2.

- Navegador Firefox 133.0.

- Fecha de captura: 02/12/2026.

- Hora de inicio: 19:42:10.123 UTC-06:00.

- Dominio: tienda-tallerdesanta[.]lat.

![Lectura inicial de la estructura HAR y sus entradas HTTP.](capturas/Dia-03-03.webp)

*Lectura inicial de la estructura HAR y sus entradas HTTP.*

### 5.2 Procesamiento del archivo JSON

```powershell
$har = Get-Content .\visita_tienda.har -Raw | ConvertFrom-Json
$har.log.entries.Count
```

Se identificaron seis solicitudes HTTP registradas.

### 5.3 Filtrado de solicitudes POST

```powershell
$posts = $har.log.entries |

Where-Object { $_.request.method -eq "POST" }
```

Se identificaron dos solicitudes relevantes.

| **Indicador**     | **Solicitud 1** | **Solicitud 2** |
|-------------------|-----------------|-----------------|
| Método            | POST            | POST            |
| Transporte        | HTTPS           | HTTP            |
| IP                | 198.51.100.24   | 198.51.100.77   |
| Ruta              | /api/pedido     | /c              |
| Puerto            | 443             | 80              |
| Respuesta         | 200 OK          | 204 No Content  |
| Tamaño del cuerpo | 84 bytes        | 374 bytes       |
| Formato           | JSON            | Texto plano     |

La diferencia temporal entre ambas solicitudes fue de dos milisegundos.

### 5.4 Inspección del contenido

```powershell
$posts[0].request.postData | Format-List *

$posts[1].request.postData | Format-List *
```

La primera solicitud contenía el nombre del comprador, número de
tarjeta, fecha de vencimiento y CVV.

La segunda contenía una cadena aparentemente codificada en hexadecimal.

### 5.5 Decodificación hexadecimal

```powershell
$payload = $posts[1].request.postData.text
$payload -match '^[0-9a-fA-F]+$'
$payload.Length % 2

$bytes = for ($i = 0; $i -lt $payload.Length; $i += 2) {
    [Convert]::ToByte($payload.Substring($i, 2), 16)
}

$decoded = [System.Text.Encoding]::UTF8.GetString([byte[]]$bytes)
```

El resultado permitió identificar una segunda transformación: la
inversión del orden de los caracteres.

### 5.6 Reversión de la ofuscación

```powershell
$chars = $decoded.ToCharArray()
[Array]::Reverse($chars)
$result = -join $chars
$result
```

Se recuperó una estructura JSON que contenía los mismos datos
financieros de la primera solicitud, además de información adicional
relacionada con el desafío.

## 6. Indicadores de compromiso (IOC)

| **Tipo**            | **Indicador**                |
|---------------------|------------------------------|
| Dominio             | tienda-tallerdesanta[.]lat |
| Dirección IP        | 198.51.100.24                |
| Dirección IP        | 198.51.100.77                |
| Endpoint sospechoso | hxxp://198.51.100[.]77/c   |
| Método HTTP         | POST                         |

Las direcciones IP pertenecen al rango TEST-NET-2, reservado para
documentación según RFC 5737. Corresponden a infraestructura simulada
del ejercicio.

## 7. Técnicas identificadas

- Suplantación de identidad mediante una tienda fraudulenta.

- Ingeniería social.

- Captura de información financiera.

- Inversión de cadenas de texto.

- Codificación hexadecimal.

- Exfiltración mediante HTTP sin protección TLS.

## 8. Correlación con incidentes anteriores

Se identificó la dirección 198.51.100.24 tanto en el incidente de
phishing del Día 2 como en la tienda fraudulenta del Día 3.

Esta coincidencia permite establecer una posible relación entre ambos
incidentes dentro del escenario simulado, aunque no demuestra por sí
sola una autoría común.

## 9. Respuesta al incidente

Medidas propuestas:

1.  Identificar y notificar a los compradores afectados.

2.  Coordinar el bloqueo y sustitución de las tarjetas comprometidas con
    sus emisores.

3.  Preservar las evidencias digitales.

4.  Revisar las transacciones potencialmente fraudulentas.

5.  Bloquear los indicadores maliciosos confirmados.

6.  Coordinar la retirada del sitio fraudulento.

7.  Monitorizar posibles actividades financieras posteriores.

8.  Alertar a otros usuarios potencialmente afectados.

## 10. Limitaciones

El análisis se realizó exclusivamente sobre el archivo HAR y no incluyó
acceso a los servidores involucrados.

No se verificó el almacenamiento posterior de los datos ni se identificó
el código exacto responsable de generar la solicitud secundaria.

## 11. Conclusión

El análisis permitió confirmar la transmisión de información financiera
de prueba hacia dos servidores diferentes, uno de ellos mediante una
solicitud HTTP con datos ofuscados.

Se identificaron y revirtieron correctamente las transformaciones
aplicadas, se recuperó la información oculta y se verificó la integridad
de la evidencia original.

La flag fue aceptada por la plataforma.

**Resultado final: investigación completada satisfactoriamente.**

*Investigación realizada en un entorno CTF autorizado con fines
educativos.*

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
