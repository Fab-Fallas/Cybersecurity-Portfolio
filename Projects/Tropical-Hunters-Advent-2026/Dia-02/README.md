# Día 02 — Una carta de Santa... con faltas

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 02/24 |
| Categoría | Misc / Análisis de correo |
| Dificultad | Muy fácil |
| Puntuación | 50 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

| **Campo**             | **Detalle**                                 |
|-----------------------|---------------------------------------------|
| Evento                | Tropical Hunters — Advent CTF 2026          |
| Categoría             | Forensics                                   |
| Dificultad            | Muy fácil                                   |
| Autor                 | nightwing                                   |
| Fecha de resolución   | 17/12/2026                                  |
| Puntuación            | 50 puntos                                   |
| Estado                | Resuelto y validado                         |
| Entorno               | Windows — PowerShell                        |
| Tipo de investigación | Email Forensics y análisis estático de HTML |

## 2. Resumen del incidente

Los empleados del taller de Santa Claus recibieron un correo electrónico
aparentemente enviado por Santa, solicitando el restablecimiento de sus
contraseñas antes de la medianoche.

El mensaje contenía errores ortográficos, mecanismos de presión
psicológica y un archivo HTML adjunto que solicitaba credenciales.

El objetivo de la investigación consistía en identificar el origen
aparente del correo, analizar los mecanismos de autenticación, detectar
posibles técnicas de suplantación y examinar el contenido del archivo
adjunto.

## 3. Evidencia proporcionada

- correo_santa.eml: correo electrónico original en formato EML.

- Tamaño observado: 3693 bytes.

El análisis se realizó mediante herramientas nativas de Windows,
evitando renderizar el correo, ejecutar el HTML o establecer conexiones
externas.

## 4. Hipótesis inicial

Se planteó un posible ataque de phishing mediante correo electrónico,
orientado al robo de credenciales.

Los principales indicadores iniciales fueron:

- Suplantación de una figura de autoridad.

- Solicitud de información confidencial.

- Urgencia mediante un límite temporal.

- Amenaza de pérdida de acceso.

- Presencia de errores ortográficos.

- Distribución de un archivo adjunto HTML.

## 5. Metodología de investigación

### 5.1 Preservación de evidencias

Se identificó SHA-256 como el mecanismo apropiado para generar una
huella digital de la evidencia.

```powershell
Get-FileHash .\correo_santa.eml -Algorithm SHA256
```

**Limitación forense:** no se conservó el hash inicial del archivo. Por
tanto, no fue posible verificar criptográficamente que su contenido
permaneciera intacto durante toda la investigación.

El procedimiento se realizó mediante operaciones de lectura sobre el
archivo original, pero esto no sustituye una verificación de integridad.

### 5.2 Inspección de encabezados

Se utilizaron las primeras 25 líneas del archivo para examinar los
encabezados del correo.

```powershell
Get-Content .\correo_santa.eml -TotalCount 25
```

Indicadores identificados:

| **Campo**                 | **Resultado**             |
|---------------------------|---------------------------|
| Nombre visible            | Santa Claus               |
| From                      | <santa@taIlerdesanta.lat> |
| Return-Path               | <santa@taIlerdesanta.lat> |
| Reply-To                  | <santa@taIlerdesanta.lat> |
| Destinatario              | <elfos@tallerdesanta.lat> |
| Fecha                     | 01/12/2026                |
| Hora                      | 21:14:09 UTC-06:00        |
| Servidor externo aparente | 198.51.100.24             |
| Servidor interno          | 10.12.24.25               |
| X-Mailer                  | Trineo Mail 0.9           |

![Inspección de encabezados y estructura MIME del mensaje de laboratorio.](capturas/Dia-02-03.webp)

*Inspección de encabezados y estructura MIME del mensaje de laboratorio.*

### 5.3 Análisis de autenticación

Se examinaron los resultados de autenticación presentes en el encabezado
Authentication-Results.

| **Mecanismo** | **Resultado** |
|---------------|---------------|
| SPF           | PASS          |
| DKIM          | NONE          |
| DMARC         | NONE          |

SPF indicaba que el servidor estaba autorizado para enviar mensajes
utilizando el dominio declarado en el remitente SMTP.

Sin embargo, esta autorización no demostraba que el dominio perteneciera
a la organización legítima.

La ausencia de DKIM y DMARC tampoco constituía por sí sola una prueba de
actividad maliciosa.

Se concluyó que superar SPF no garantiza la legitimidad de un correo
electrónico.

Los resultados fueron interpretados a partir de los encabezados
proporcionados por el ejercicio, sin realizar verificaciones DNS
independientes.

### 5.4 Identificación de Typosquatting

Durante la comparación entre el dominio del remitente y el dominio del
destinatario, se identificó una sustitución visual de caracteres.

| **Dominio** | **Valor**             |
|-------------|-----------------------|
| Legítimo    | tallerdesanta[.]lat |
| Fraudulento | taIlerdesanta[.]lat |

El dominio fraudulento utilizaba una letra I mayúscula en lugar de una l
minúscula.

| **Carácter** | **ASCII decimal** | **Hexadecimal** |
|--------------|-------------------|-----------------|
| l            | 108               | 6C              |
| I            | 73                | 49              |

Esta técnica permite crear dominios visualmente similares a los
legítimos mediante caracteres diferentes.

Se identificó una técnica de Typosquatting basada en caracteres ASCII
visualmente confundibles.

### 5.5 Reconstrucción del recorrido del correo

Se analizaron los encabezados Received en orden cronológico, de abajo
hacia arriba.

Servidor externo aparente

198.51.100.24

```text
| ESMTP → Servidor de correo interno
```

10.12.24.25

```text
| LMTP → Buzón de los empleados
```

Línea temporal:

| **Evento**                     | **Hora UTC-06:00** |
|--------------------------------|--------------------|
| Fecha declarada del mensaje    | 21:14:09           |
| Recepción por servidor interno | 21:14:10           |
| Entrega al buzón               | 21:14:11           |

Se identificó que 10.12.24.25 pertenece al rango privado 10.0.0.0/8.

La dirección 198.51.100.24 pertenece a TEST-NET-2, un rango reservado
para documentación y ejemplos según RFC 5737.

Por tanto, esta dirección representa infraestructura simulada y no debe
interpretarse como una IP pública real atribuible al atacante.

### 5.6 Análisis del cuerpo del mensaje

Se inspeccionó el resto del correo mediante PowerShell.

```powershell
Get-Content .\correo_santa.eml | Select-Object -Skip 25
```

El mensaje solicitaba a los empleados:

- Introducir su nombre de usuario.

- Introducir su contraseña actual.

- Establecer una nueva contraseña.

- Completar el procedimiento antes de medianoche.

- No informar a otras personas.

Se identificaron mecanismos de ingeniería social basados en autoridad,
urgencia, miedo y aislamiento de la víctima.

### 5.7 Identificación del archivo adjunto

Se examinaron los encabezados MIME correspondientes al adjunto.

Content-Type: text/html; charset="utf-8"

Content-Transfer-Encoding: base64

Content-Disposition: attachment;

filename="Reinicio_Clave.html"

| **Propiedad**                 | **Resultado**       |
|-------------------------------|---------------------|
| Nombre                        | Reinicio_Clave.html |
| Tipo de contenido             | text/html           |
| Codificación de caracteres    | UTF-8               |
| Codificación de transferencia | Base64              |

Se determinó que el contenido estaba codificado y no necesariamente
cifrado.

Base64 es un mecanismo de representación de datos y no proporciona
confidencialidad.

### 5.8 Extracción y decodificación

Se extrajo manualmente el bloque Base64, excluyendo los encabezados MIME
y los delimitadores.

El contenido se almacenó en un archivo independiente:

adjunto_base64.txt

Posteriormente, se utilizaron funciones de .NET desde PowerShell para
recuperar el código HTML.

```powershell
$base64 = Get-Content .\adjunto_base64.txt -Raw

$bytes = [System.Convert]::FromBase64String($base64)

$html = [System.Text.Encoding]::UTF8.GetString($bytes)
```

Para visualizar el contenido:

```powershell
$html
```

Este procedimiento permitió inspeccionar el código fuente sin
renderizarlo en un navegador ni ejecutar sus instrucciones.

### 5.9 Diagnóstico y resolución de errores

Durante la extracción se presentaron dos errores.

| **Error**             | **Causa identificada** | **Solución**                           |
|-----------------------|------------------------|----------------------------------------|
| PathNotFound          | Archivo inexistente.   | Crear el archivo correspondiente.      |
| ArgumentNullException | Archivo sin contenido. | Incorporar y guardar el bloque Base64. |

Se utilizaron comandos de diagnóstico:

```powershell
Get-ChildItem
```

Test-Path .\adjunto_base64.txt

```powershell
Get-Item .\adjunto_base64.txt |

Select-Object Name, Length
```

El procedimiento permitió identificar la causa raíz de los errores antes
de repetir la decodificación.

### 5.10 Análisis estático del HTML

El código recuperado contenía un formulario que simulaba una página de
restablecimiento de contraseñas.

Se identificaron tres campos:

| **Campo** | **Tipo** |
|-----------|----------|
| usuario   | text     |
| clave     | password |
| nueva     | password |

Se investigaron posibles mecanismos de transmisión de información.

| **Elemento**            | **Resultado**    |
|-------------------------|------------------|
| Formulario HTML         | Presente         |
| Atributo action         | Ausente          |
| Atributo method         | Ausente          |
| JavaScript              | No identificado  |
| Redirecciones           | No identificadas |
| Destino de credenciales | No identificado  |
| Botón de envío          | type="button"    |
| Comentarios HTML        | Presentes        |

Aunque el formulario simulaba una página de recopilación de
credenciales, no se identificó un mecanismo explícito para
transmitirlas.

Por tanto, no fue posible demostrar una exfiltración efectiva de
información mediante el código analizado.

### 5.11 Recuperación de información oculta

Durante la inspección del código fuente se identificó un comentario HTML
que contenía:

- Una nota interna relacionada con la recopilación de contraseñas.

- La firma del grupo denominado Los Traviesos.

- La flag del reto.

- La pieza 02/24 *(redactado)*

La flag fue introducida en la plataforma y aceptada correctamente.

## 6. Resultados de la investigación

- Correo sospechoso identificado.

- Encabezados SMTP y MIME analizados.

- Resultados SPF, DKIM y DMARC interpretados.

- Técnica de Typosquatting identificada.

- Recorrido aparente del correo reconstruido.

- Adjunto Base64 extraído y decodificado.

- Código HTML analizado estáticamente.

- Posible intención de robo de credenciales identificada.

- Ausencia de un mecanismo explícito de transmisión documentada.

- Flag recuperada y validada.

- Pieza 02/24 *(redactado)*

## 7. Relación con MITRE ATT&CK

| **Técnica**                     | **Identificador** | **Relación**                                                               |
|---------------------------------|-------------------|----------------------------------------------------------------------------|
| Spearphishing Attachment        | T1566.001         | Distribución de un adjunto mediante correo fraudulento.                    |
| Masquerading                    | T1036             | Suplantación de identidad y apariencia legítima, como relación conceptual. |
| Acquire Infrastructure: Domains | T1583.001         | Posible utilización de un dominio similar al legítimo.                     |

Estas asociaciones son orientativas. El ejercicio no demuestra la
adquisición real de infraestructura, ejecución de malware, compromiso
efectivo de cuentas ni exfiltración de credenciales.

## 8. Aplicación en un entorno SOC

### 8.1 Identificación y clasificación

En un incidente real, se identificarían los usuarios que:

- Recibieron el correo.

- Abrieron el mensaje.

- Abrieron el archivo adjunto.

- Introdujeron información confidencial.

- Presentaron indicadores de compromiso.

La prioridad se determinaría según el nivel de exposición, los
privilegios de las cuentas y el impacto potencial.

### 8.2 Contención

Ante una posible exposición de credenciales, se recomendaría:

- Restablecer las contraseñas afectadas.

- Revocar sesiones y tokens cuando corresponda.

- Revisar los métodos de autenticación multifactor.

- Retirar el correo de los buzones afectados.

- Bloquear los indicadores maliciosos debidamente confirmados.

- Aislar endpoints cuando existan evidencias o riesgos de compromiso del
  dispositivo.

Se estableció una distinción entre compromiso de identidad y compromiso
del endpoint.

### 8.3 Investigación posterior a la contención

El restablecimiento de una contraseña no garantiza la eliminación
completa de una amenaza.

Se recomendaría investigar:

- Autenticaciones anómalas.

- Mecanismos de persistencia.

- Cambios de privilegios.

- Aplicaciones OAuth sospechosas.

- Nuevos métodos MFA.

- Reglas de reenvío de correo.

- Posible movimiento lateral.

- Actividad no autorizada en otros recursos.

Estas acciones permitirían determinar el alcance del incidente y
orientar la erradicación.

### 8.4 Contención y erradicación

Se reforzó la diferencia entre ambas fases:

- Contención: limitar el acceso y el impacto de la amenaza.

- Erradicación: eliminar las causas del compromiso y los mecanismos de
  persistencia identificados.

## 9. Registro personal de aprendizaje

**Fortalezas demostradas**

- Identificación inicial de un posible ataque de phishing.

- Propuesta autónoma de análisis SPF, DKIM y DMARC.

- Comprensión de que la autenticación no garantiza legitimidad.

- Identificación de dominios visualmente similares.

- Reconocimiento de direccionamiento IP privado.

- Formulación de hipótesis sobre robo de credenciales.

- Propuesta de extracción independiente del adjunto.

- Distinción entre codificación y cifrado.

- Reconocimiento de la ausencia de evidencias de transmisión.

- Priorización de usuarios según su exposición.

- Razonamiento sobre persistencia, movimiento lateral y escalada de
  privilegios.

**Áreas de mejora**

| **Concepto**               | **Dificultad identificada**                                             | **Acción de refuerzo**                                  | **Prioridad** |
|----------------------------|-------------------------------------------------------------------------|---------------------------------------------------------|---------------|
| Preservación de evidencias | No se conservó el hash inicial.                                         | Registrar hashes antes y después de cada investigación. | Alta          |
| Encabezados Received       | Dificultad para identificar el origen aparente.                         | Practicar reconstrucción de recorridos SMTP.            | Alta          |
| Análisis estático          | Confusión entre lectura y ejecución.                                    | Inspeccionar código sin renderizarlo.                   | Alta          |
| PowerShell                 | Errores por archivos inexistentes y vacíos.                             | Validar rutas, contenido y variables.                   | Media         |
| Direccionamiento IP        | Desconocimiento inicial de rangos de documentación.                     | Repasar rangos privados y reservados.                   | Media         |
| MIME y Base64              | Necesidad de orientación técnica.                                       | Practicar extracción y decodificación de adjuntos.      | Media         |
| Formularios HTML           | Conocimientos iniciales limitados.                                      | Estudiar action, method, inputs y JavaScript.           | Media         |
| Respuesta a incidentes     | Aislamiento del endpoint como primera medida ante robo de credenciales. | Diferenciar contención de identidad y endpoint.         | Alta          |

## 10. Evolución respecto al Día 1

Se observó una mejora en la capacidad de diferenciar codificación y
cifrado.

Mientras que en el primer reto se interpretó inicialmente una secuencia
codificada como posible cifrado, durante el segundo reto se reconoció de
manera autónoma que la información ilegible podía corresponder a una
codificación.

También se evidenció una mejora en la formulación de hipótesis y en la
capacidad de reconocer las limitaciones de las evidencias disponibles.

## 11. Limitaciones de la investigación

- No se conservó el hash SHA-256 inicial.

- No se verificaron independientemente los registros DNS de
  autenticación.

- No se realizó análisis dinámico del adjunto.

- No se establecieron conexiones con infraestructura externa.

- No se demostró transmisión efectiva de credenciales.

- Las direcciones y los escenarios corresponden a un entorno CTF
  simulado.

## 12. Conclusión

El reto permitió desarrollar habilidades de análisis forense de correo
electrónico, autenticación, identificación de dominios fraudulentos,
interpretación de encabezados SMTP, extracción de adjuntos MIME y
decodificación Base64.

La investigación se realizó mediante análisis estático, utilizando
herramientas nativas de Windows y sin ejecutar el archivo adjunto.

Además, se aplicaron conceptos de respuesta a incidentes, priorización
basada en riesgo, compromiso de identidades, contención y erradicación.

El principal aprendizaje consistió en comprender que una investigación
debe fundamentarse en evidencias verificables, diferenciando las
hipótesis de los hechos confirmados y reconociendo las limitaciones del
procedimiento.

**Tropical Hunters 2026 — Día 02: completado y validado.**

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
