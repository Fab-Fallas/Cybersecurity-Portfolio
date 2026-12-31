# Día 11 — Invitación ajena a la posada

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 11/24 |
| Categoría | Web Security / IDOR |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

| **Campo**              | **Detalle**                                        |
|------------------------|----------------------------------------------------|
| Identificador del caso | TH2026-D11-WEB                                     |
| Fecha de investigación | 21/12/2026                                         |
| Categoría              | Web Security                                       |
| Vulnerabilidad         | Insecure Direct Object Reference (IDOR)            |
| Clasificación OWASP    | Broken Access Control                              |
| Clasificación CWE      | CWE-639                                            |
| Entorno                | Laboratorio CTF autorizado                         |
| Estado                 | Flag encontrada, pendiente de confirmar validación |

## 2. Objetivo de la investigación

Analizar el funcionamiento del sistema de invitaciones a la posada de
Los Traviesos, identificar posibles deficiencias en sus mecanismos de
control de acceso y localizar información relevante para la
investigación sobre la desaparición de Santa Claus.

## 3. Herramientas utilizadas

- Navegador web.

- Herramientas de codificación y decodificación Base64.

- Análisis manual de parámetros URL.

- Capturas de pantalla para la documentación de evidencias.

## 4. Metodología de investigación

### 4.1 Análisis inicial de la aplicación

Se examinó el funcionamiento del sistema de consulta de invitaciones,
identificando que la aplicación utilizaba un parámetro denominado c para
determinar el recurso solicitado.

Endpoint analizado:

/invitacion?c=

Se identificó que el valor del parámetro correspondía a una cadena
codificada en Base64.

### 4.2 Análisis del identificador

Mediante la decodificación del parámetro se determinó que las
invitaciones utilizaban identificadores con una estructura predecible:

TRV-NNNN

Donde:

- TRV corresponde al prefijo del identificador.

- NNNN corresponde a un valor numérico de cuatro posiciones.

Este hallazgo permitió formular la hipótesis de que las invitaciones
podían encontrarse asociadas a identificadores secuenciales.

### 4.3 Identificación de la vulnerabilidad

Se realizaron pruebas manuales de modificación del identificador dentro
del entorno autorizado del CTF.

Durante las pruebas se observó que la aplicación devolvía información
correspondiente a diferentes invitaciones sin aplicar una comprobación
efectiva de autorización sobre los recursos consultados.

El comportamiento observado permitió identificar una vulnerabilidad de
tipo IDOR.

La codificación Base64 no representaba un mecanismo de protección,
debido a que es reversible y no proporciona confidencialidad ni control
de acceso.

### 4.4 Enumeración manual de recursos

Se realizó una enumeración manual de identificadores, examinando las
respuestas obtenidas hasta localizar una invitación de especial interés
para la investigación.

El identificador encontrado fue:

TRV-0023

Su representación en Base64 corresponde a:

VFJWLTAwMjM=

La aplicación devolvió una invitación perteneciente a una lista privada,
asociada al jefe de Los Traviesos.

## 5. Evidencia obtenida

| **Campo**   | **Valor observado**                              |
|-------------|--------------------------------------------------|
| Código      | TRV-0023                                         |
| Estado      | Confirmada                                       |
| Lista       | Privada                                          |
| Invitado    | ^^ (el Jefe)                                     |
| Mesa        | Principal                                        |
| Carga       | La carga grande, roja y barbuda                  |
| Nota        | Traer abrigo, allá arriba amanece cerca de 0 °C. |
| Firma       | Los Traviesos ^^                                 |
| Pieza 11/24 | *(redactado)* |

**Flag recuperada:**

TH{REDACTED}

**Evidencia visual:** captura de pantalla de la invitación privada
TRV-0023, donde se observan los datos del invitado, la flag y la pieza
correspondiente al día 11.

## 6. Análisis de la vulnerabilidad

**Nombre:** Insecure Direct Object Reference (IDOR).

**Categoría:** Broken Access Control.

**CWE-639:** Authorization Bypass Through User-Controlled Key.

La vulnerabilidad consiste en permitir que un usuario acceda a recursos
mediante identificadores controlados por el cliente, sin verificar
adecuadamente si posee autorización para consultar dichos recursos.

En este caso, la modificación del parámetro permitió acceder a
información correspondiente a invitaciones privadas.

La causa principal no corresponde al uso de Base64 ni a la
predictibilidad de los identificadores, sino a la ausencia de controles
efectivos de autorización a nivel de objeto.

## 7. Evaluación del impacto

| **Principio de seguridad** | **Impacto observado**     |
|----------------------------|---------------------------|
| Confidencialidad           | Comprometida              |
| Integridad                 | No se demostró afectación |
| Disponibilidad             | No se demostró afectación |

La vulnerabilidad permite la exposición de información privada a
usuarios que no deberían tener acceso a ella.

En un entorno real, una vulnerabilidad equivalente podría ocasionar
exposición de datos personales, información comercial, documentos
internos u otros registros sensibles.

No se realizaron modificaciones ni eliminaciones de registros durante
las pruebas documentadas.

## 8. Recomendaciones de mitigación

- Implementar controles de autorización del lado del servidor para cada
  recurso solicitado.

- Verificar que el usuario autenticado posea los permisos
  correspondientes sobre la invitación.

- Aplicar una política de denegación por defecto.

- Evitar utilizar Base64 como mecanismo de protección de información.

- Utilizar identificadores no predecibles como medida complementaria, no
  como sustituto de la autorización.

- Implementar mecanismos de registro y monitoreo de accesos anómalos.

- Incorporar limitación de solicitudes como medida de defensa adicional.

- Realizar pruebas de seguridad orientadas a detectar accesos
  horizontales y verticales no autorizados.

- Devolver códigos HTTP apropiados ante solicitudes no autorizadas.

## 9. Correlación con la investigación principal

La invitación localizada contiene referencias relevantes para la
investigación:

- La descripción de una carga grande, roja y barbuda podría corresponder
  a Santa Claus.

- La referencia a temperaturas cercanas a 0 °C podría indicar una
  ubicación elevada o de clima frío.

- La firma mantiene la relación narrativa con Los Traviesos.

- El invitado identificado como el Jefe podría representar una figura de
  autoridad dentro de la organización.

Estas observaciones constituyen indicios que deberán correlacionarse con
las evidencias de otros retos.

Por sí solas, no permiten determinar una ubicación geográfica exacta ni
confirmar definitivamente la identidad de la carga.

## 10. Conocimientos adquiridos

Durante la resolución del reto se reforzaron los siguientes conceptos:

- Análisis de parámetros HTTP.

- Codificación y decodificación Base64.

- Identificación de patrones predecibles.

- Enumeración manual de recursos.

- Vulnerabilidades IDOR.

- Broken Access Control.

- Diferencias entre autenticación y autorización.

- Controles de acceso a nivel de objeto.

- Evaluación del impacto sobre la tríada CIA.

- Diferencias entre los códigos HTTP 401, 403 y 404.

## 11. Retroalimentación técnica

Se identificó una confusión inicial entre los códigos HTTP 401 y 403.

La distinción correcta es:

- **401:** ausencia de credenciales de autenticación válidas.

- **403:** el servidor comprende la solicitud, pero rechaza el acceso.

- **404:** recurso inexistente o cuya existencia se decide ocultar.

También se reforzó que sustituir identificadores secuenciales por UUID
aleatorios dificulta su descubrimiento, pero no elimina una
vulnerabilidad IDOR.

## 12. Conclusión

La investigación permitió identificar una vulnerabilidad de control de
acceso en el sistema de invitaciones de Los Traviesos.

Mediante el análisis de parámetros, la identificación de patrones y la
enumeración manual de recursos, se consiguió localizar una invitación
privada asociada al jefe de la organización.

El hallazgo permitió recuperar la flag correspondiente al día 11 y una
nueva pieza de la investigación principal.

La resolución demuestra la importancia de implementar mecanismos de
autorización del lado del servidor, independientemente del formato,
codificación o complejidad de los identificadores utilizados.

**Resultado:** objetivo técnico alcanzado.

**Flag:** TH{REDACTED}

**Pieza recuperada:** 11/24 — la.

**Firma encontrada:** Los Traviesos ^^.

## Flujo de análisis (esquema conceptual)

```mermaid
flowchart LR
    A[Identidad autenticada] --> B[Solicitud de recurso]
    B --> C{¿Autoriza el servidor el objeto?}
    C -->|Sí| D[Acceso permitido]
    C -->|No| E[Denegación esperada]
    C -. Control ausente .-> F[Exposición de datos de otro objeto]
```

*Diagrama elaborado a partir del informe. No es una captura de la plataforma ni una nueva prueba.*

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
