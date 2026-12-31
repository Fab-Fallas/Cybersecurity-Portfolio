# Día 06 — ¿Quién borró la lista?

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 06/24 |
| Categoría | Forensics / Eventos de Windows |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

**Reto:** ¿Quién borró la lista?  
**Categoría:** Forensics  
**Dificultad:** Fácil  
**Autor:** nightwing  
**Puntuación:** 100 puntos  
**Fecha de resolución:** 19 de diciembre de 2026  
**Estado:** Flag recuperada e integridad verificada.

## 1. Resumen ejecutivo

Se realizó una investigación forense sobre los registros de seguridad de
un controlador de dominio, tras reportarse la desaparición de un archivo
crítico del servidor principal del taller.

Mediante el filtrado y la correlación de eventos de Windows, se
identificó una sesión remota asociada a la cuenta elfo.temporal,
originada desde el equipo TALLER-TEMP-01, con dirección IP 10.12.24.37.

Durante dicha sesión se registró la enumeración de un directorio y la
creación de un proceso PowerShell con instrucciones codificadas en
Base64.

La decodificación permitió identificar instrucciones destinadas a
transferir información hacia un recurso compartido de red y eliminar
tanto el archivo principal como su respaldo.

## 2. Objetivos

- Identificar la cuenta involucrada.

- Determinar el equipo y la dirección IP de origen.

- Reconstruir las actividades realizadas durante la sesión.

- Identificar el mecanismo de eliminación.

- Investigar posibles acciones de exfiltración.

- Preservar la integridad de la evidencia original.

## 3. Identificación y preservación de evidencia

| **Propiedad**           | **Valor**        |
|-------------------------|------------------|
| Archivo                 | dc_eventos.jsonl |
| Formato                 | JSON Lines       |
| Tamaño                  | 1.206.135 bytes  |
| Registros               | 3.000            |
| Algoritmo de integridad | SHA-256          |

**Hash inicial:**

C03A6D1CBBC707934E09DF6D8664D6568F3ECC2E4DD90F18221036E45EAD5917

**Hash posterior al análisis:**

C03A6D1CBBC707934E09DF6D8664D6568F3ECC2E4DD90F18221036E45EAD5917

**Resultado:** PASS. Ambos hashes coinciden exactamente.

![Inventario de tamaño y huella SHA-256 del conjunto de eventos de Windows.](capturas/Dia-06-03.webp)

*Inventario de tamaño y huella SHA-256 del conjunto de eventos de Windows.*

## 4. Herramientas utilizadas

- Windows PowerShell 5.1.

```powershell
- ConvertFrom-Json.

- ConvertTo-Json.

- Where-Object.

- Group-Object.

- Sort-Object.

- Get-FileHash.
```

- Bibliotecas de conversión y codificación de .NET.

No se ejecutó el contenido sospechoso recuperado. El análisis del
comando se realizó de forma estática.

## 5. Inventario de eventos

| **Event ID** | **Descripción**                      | **Cantidad** |
|--------------|--------------------------------------|--------------|
| 4634         | Finalización de sesión               | 1.214        |
| 4624         | Inicio de sesión exitoso             | 1.214        |
| 4688         | Creación de procesos                 | 453          |
| 4625         | Inicio de sesión fallido             | 115          |
| 4672         | Asignación de privilegios especiales | 4            |
| **Total**    |                                      | **3.000**    |

No se encontraron eventos de tipo 4660, correspondientes a la
eliminación de objetos.

## 6. Metodología de investigación

Inicialmente se aplicó una estrategia retrospectiva, partiendo del
impacto conocido: la eliminación del archivo.

Ante la ausencia de eventos directos de eliminación, se realizó un
inventario de los identificadores disponibles y se seleccionaron los
eventos 4688 como fuente alternativa.

Las búsquedas iniciales de comandos de eliminación no produjeron
coincidencias. Posteriormente se modificó el enfoque para buscar
referencias al directorio afectado mediante la palabra clave lista.

Esta búsqueda permitió identificar un proceso asociado a la cuenta
elfo.temporal.

Mediante el identificador de sesión 0x4b69b68, se correlacionaron los
procesos relacionados y se identificó una ejecución de PowerShell con un
comando codificado.

El contenido fue extraído y decodificado utilizando Base64 y UTF-16LE.

Finalmente, se correlacionó la sesión con un evento 4624 para
identificar la máquina de origen.

## 7. Identificación de la sesión

| **Campo**                   | **Valor**              |
|-----------------------------|------------------------|
| Usuario                     | elfo.temporal          |
| Dominio                     | TALLER                 |
| Equipo de origen            | TALLER-TEMP-01         |
| IP de origen                | 10.12.24.37            |
| Puerto de origen            | 56195                  |
| Servidor                    | DC01.tallerdesanta.lat |
| Logon ID                    | 0x4b69b68              |
| Logon Type                  | 10 — RemoteInteractive |
| Proceso de inicio de sesión | User32                 |
| Autenticación               | Negotiate              |
| Token elevado               | Sí                     |
| EventRecordID               | 186463                 |

## 8. Línea temporal del incidente

Fecha: 1 de diciembre de 2026. Zona horaria: UTC-6.

| **Hora**     | **Actividad**                                                              |
|--------------|----------------------------------------------------------------------------|
| 23:08:21.250 | Inicio de sesión remoto exitoso.                                           |
| 23:11:09.250 | Enumeración del directorio C:\Taller\Lista.                                |
| 23:11:42.250 | Creación de un proceso PowerShell con comando codificado y ventana oculta. |

El proceso sospechoso se registró 3 minutos y 21 segundos después del
inicio de sesión.

## 9. Análisis del contenido recuperado

El comando decodificado permitió identificar las siguientes acciones
previstas:

- Transferencia del archivo mapa_de_ruta_nochebuena.kml.

- Utilización del recurso compartido \\10.12.24.37\botin$ como destino.

- Eliminación del archivo buenos_y_traviesos.csv.

- Eliminación del respaldo buenos_y_traviesos.bak.

- Supresión de errores no terminantes durante la eliminación del
  respaldo.

- Ocultamiento del contenido mediante Base64.

- Ejecución de PowerShell con ventana oculta.

Se identificó además la firma textual «Los Traviesos», cuya autenticidad
no pudo verificarse independientemente.

La dirección IP de destino de la transferencia coincide con la dirección
IP de origen de la sesión remota.

## 10. Indicadores de compromiso y artefactos relevantes

| **Tipo**                                | **Indicador**               |
|-----------------------------------------|-----------------------------|
| Cuenta de interés                       | TALLER\elfo.temporal        |
| Dirección IP interna                    | 10.12.24.37                 |
| Equipo                                  | TALLER-TEMP-01              |
| Sesión                                  | 0x4b69b68                   |
| Recurso compartido                      | botin$                     |
| Directorio afectado                     | C:\Taller\Lista             |
| Proceso de interés                      | powershell.exe              |
| Argumento sospechoso                    | -EncodedCommand             |
| Archivo seleccionado para transferencia | mapa_de_ruta_nochebuena.kml |
| Archivo seleccionado para eliminación   | buenos_y_traviesos.csv      |
| Respaldo seleccionado para eliminación  | buenos_y_traviesos.bak      |

Estos indicadores deben interpretarse dentro del contexto del incidente
y no constituyen individualmente evidencia de actividad maliciosa.

## 11. Clasificación MITRE ATT&CK

| **Técnica**                     | **Identificador** |
|---------------------------------|-------------------|
| Remote Desktop Protocol         | T1021.001         |
| Windows Command Shell           | T1059.003         |
| PowerShell                      | T1059.001         |
| File and Directory Discovery    | T1083             |
| Obfuscated Files or Information | T1027             |
| Hidden Window                   | T1564.003         |
| Data Destruction                | T1485             |

Las técnicas se identificaron a partir de los comportamientos
registrados y las instrucciones recuperadas. La ejecución exitosa de
todas las acciones no pudo comprobarse.

## 12. Impacto sobre la tríada CIA

**Confidencialidad:** posible exposición del mapa de ruta mediante una
transferencia hacia un recurso compartido de red.

**Integridad:** eliminación intencionada del archivo principal y su
respaldo, según las instrucciones recuperadas.

**Disponibilidad:** desaparición del archivo crítico reportada en el
escenario.

## 13. Recomendaciones de seguridad

- Investigar y restringir temporalmente la cuenta involucrada.

- Aislar el equipo de origen para preservar evidencia adicional.

- Revisar los permisos de cuentas temporales.

- Restringir el acceso remoto a controladores de dominio.

- Aplicar el principio de mínimo privilegio.

- Habilitar auditorías de acceso y eliminación de archivos críticos.

- Implementar PowerShell Script Block Logging.

- Centralizar los eventos de seguridad en un SIEM.

- Implementar respaldos protegidos contra modificaciones y
  eliminaciones.

- Revisar los registros SMB para confirmar la transferencia de
  información.

## 14. Limitaciones de la investigación

Los registros de creación de procesos permiten identificar las
instrucciones utilizadas, pero no demuestran por sí solos que la
transferencia y las eliminaciones finalizaran exitosamente.

No se dispone de evidencia directa de tráfico de red, auditoría de
archivos ni registros del recurso compartido de destino.

La cuenta utilizada fue identificada, pero no puede atribuirse
inequívocamente la actividad a una persona física.

## 15. Resultados del CTF

**Flag:** TH{REDACTED}

**Pieza 06/24:** *(redactado)*

**Integridad de evidencia:** PASS.

**Validación de la flag en la plataforma:** pendiente de confirmación.

## 16. Conclusión

La investigación permitió reconstruir una secuencia de acceso remoto,
reconocimiento del sistema de archivos y ejecución de instrucciones
ofuscadas destinadas a transferir y destruir información.

La correlación mediante identificadores de sesión fue fundamental para
relacionar los eventos de creación de procesos con el inicio de sesión
correspondiente.

Se recuperaron satisfactoriamente la flag y la sexta pieza del
rompecabezas, preservando la integridad de la evidencia original.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
