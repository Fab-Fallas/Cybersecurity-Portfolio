# Día 01 — Tu aguinaldo está retenido

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 01/24 |
| Categoría | Misc / OSINT |
| Dificultad | Muy fácil |
| Puntuación | 50 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

| **Campo**             | **Detalle**                        |
|-----------------------|------------------------------------|
| Evento                | Tropical Hunters — Advent CTF 2026 |
| Categoría             | MISC                               |
| Dificultad            | Muy fácil                          |
| Autor                 | nightwing                          |
| Fecha de resolución   | 17/12/2026                         |
| Estado                | Resuelto y validado                |
| Entorno               | Windows — PowerShell               |
| Tipo de investigación | Análisis estático de smishing      |

## 2. Resumen del incidente

El personal del taller de Santa Claus recibió mensajes SMS fraudulentos
que indicaban que su aguinaldo estaba retenido. Los mensajes incluían un
enlace acortado y solicitaban confirmar el pago antes de una hora
determinada.

El objetivo de la investigación consistía en identificar el destino real
del enlace, analizar la información oculta y recuperar la primera pieza
del rompecabezas.

## 3. Evidencias proporcionadas

- sms_elfos.txt: registro de mensajes SMS reenviados por los empleados.

- chlat_export.csv: registro del servicio de acortamiento de enlaces.

![Inspección inicial de las columnas del archivo de registros CSV.](capturas/Dia-01-02.webp)

*Inspección inicial de las columnas del archivo de registros CSV.*

## 4. Identificación de indicadores

| **Indicador**         | **Valor**                    |
|-----------------------|------------------------------|
| Remitente visible     | TALLER-PAGOS                 |
| Fecha del SMS         | 01/12/2026                   |
| Hora                  | 19:52                        |
| Dominio inicial       | ch.lat                       |
| Identificador inicial | Ag24                         |
| Técnica de ataque     | Smishing                     |
| Ingeniería social     | Urgencia y pérdida económica |

El mensaje utilizaba la identidad aparente de un departamento interno y
establecía un límite temporal para presionar a las víctimas.

## 5. Metodología de investigación

### 5.1 Reconocimiento de evidencias

Se inspeccionaron los mensajes SMS para identificar indicadores
sospechosos.

Posteriormente, se consultaron los encabezados del CSV mediante
PowerShell:

```powershell
Get-Content .\chlat_export.csv -TotalCount 1
```

Columnas identificadas:

- codigo

- destino

- creado

### 5.2 Correlación de registros

Se utilizó el identificador extraído del SMS como criterio de búsqueda.

Búsqueda textual:

```powershell
Select-String -Path .\chlat_export.csv -Pattern "Ag24"
```

Búsqueda estructurada:

```powershell
Import-Csv .\chlat_export.csv | Where-Object { $_.codigo -ceq "Ag24"
}
```

La búsqueda estructurada permitió consultar específicamente la columna
codigo, evitando coincidencias irrelevantes en otros campos.

### 5.3 Reconstrucción de redirecciones

Se identificó una cadena compuesta por tres enlaces acortados.

SMS fraudulento

```text
ch[.]lat/Ag24 → ch[.]lat/q7Rz → ch[.]lat/Tw9k → tallerdesanta[.]lat/aguinaldo/confirmar → Parámetro ref codificado
```

Para visualizar el registro completo se utilizó:

```powershell
Import-Csv .\chlat_export.csv | Where-Object { $_.codigo -ceq "Tw9k"
} | Format-List *
```

### 5.4 Análisis temporal

| **Evento**                   | **Hora local UTC-06:00** |
|------------------------------|--------------------------|
| Creación de Tw9k             | 19:35:07                 |
| Creación de q7Rz             | 19:38:07                 |
| Creación de Ag24             | 19:41:07                 |
| Registro del SMS fraudulento | 19:52                    |

Se identificó un intervalo constante de tres minutos entre la creación
de los enlaces.

Este patrón es compatible con una preparación previa de la campaña,
aunque no constituye evidencia suficiente para atribuirla a una persona
determinada.

### 5.5 Identificación de información codificada

El destino final contenía un parámetro denominado ref, compuesto por
secuencias hexadecimales precedidas por el símbolo %.

Se identificó la técnica como URL Encoding o Percent-Encoding.

Ejemplo de interpretación:

| **Hexadecimal** | **Decimal** | **ASCII** |
|-----------------|-------------|-----------|
| %72             | 114         | r         |
| %75             | 117         | u         |
| %6D             | 109         | m         |
| %62             | 98          | b         |
| %6F             | 111         | o         |

La secuencia inicial representaba la palabra rumbo.

### 5.6 Decodificación

Se extrajo la URL del registro, se aisló el parámetro y se decodificó su
contenido utilizando PowerShell y .NET.

```powershell
$url = (Import-Csv .\chlat_export.csv | Where-Object { $_.codigo
-ceq "Tw9k" }).destino

$ref = ($url -split 'ref=', 2)[1]

[System.Uri]::UnescapeDataString($ref)
```

El procedimiento permitió recuperar la información oculta y la flag del
reto sin establecer conexiones externas.

## 6. Resultados

- Destino final identificado.

- Cadena de redirecciones reconstruida.

- Información codificada recuperada.

- Flag encontrada y aceptada por la plataforma.

- Pieza 01/24 *(redactado)*

- Investigación realizada de forma estática.

## 7. Relación con MITRE ATT&CK

| **Técnica**                     | **Identificador** | **Relación**                                                  |
|---------------------------------|-------------------|---------------------------------------------------------------|
| Spearphishing Link              | T1566.002         | Distribución de enlaces mediante ingeniería social.           |
| Obfuscated Files or Information | T1027             | Posible relación conceptual con la ocultación de información. |

Estas asociaciones son orientativas y no constituyen una atribución
definitiva de técnicas observadas en un incidente real.

## 8. Aplicación en un entorno SOC

En un incidente real, la metodología podría utilizarse para:

- Investigar campañas de smishing.

- Correlacionar indicadores entre diferentes fuentes.

- Identificar destinos ocultos mediante redirecciones.

- Analizar parámetros codificados.

- Apoyar la creación de reglas de detección.

- Documentar líneas temporales de incidentes.

- Contribuir a reducir los tiempos de detección y respuesta.

## 9. Registro personal de aprendizaje

**Fortalezas demostradas**

- Identificación de posibles indicadores de compromiso.

- Formulación de hipótesis de investigación.

- Propuesta de filtrado de registros.

- Reconstrucción autónoma de redirecciones.

- Comprensión del impacto del tiempo de respuesta en un SOC.

- Interpretación de valores hexadecimales mediante ASCII.

**Áreas de mejora**

| **Concepto**           | **Dificultad identificada**                               | **Acción de refuerzo**                      | **Prioridad** |
|------------------------|-----------------------------------------------------------|---------------------------------------------|---------------|
| Integridad digital     | Confusión con correlación de evidencias.                  | Practicar verificación SHA-256.             | Alta          |
| Codificación y cifrado | Interpretación inicial del Percent-Encoding como cifrado. | Diferenciar encoding, encryption y hashing. | Alta          |
| Estructura de URL      | Dificultad inicial para identificar el código del enlace. | Practicar análisis de componentes de URLs.  | Media         |
| Reputación de dominios | Sospecha basada en la extensión .lat.                     | Evaluar indicadores dentro de su contexto.  | Media         |
| PowerShell             | Dificultad para construir comandos complejos.             | Practicar pipelines, variables y filtrado.  | Media         |

## 10. Conclusión

El reto permitió aplicar una metodología de investigación basada en
reconocimiento, extracción de indicadores, correlación de registros,
formulación de hipótesis y análisis de información codificada.

La resolución se realizó mediante herramientas nativas de Windows, sin
necesidad de acceder a sitios potencialmente maliciosos.

El principal aprendizaje fue comprender que una investigación de
ciberseguridad no depende exclusivamente de conocer herramientas, sino
de desarrollar un razonamiento lógico que permita identificar,
relacionar e interpretar evidencias.

**Tropical Hunters 2026 — Día 01: completado.**

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
