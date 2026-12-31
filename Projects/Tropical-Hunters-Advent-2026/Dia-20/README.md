# Día 20 — Jefe por un día

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 20/24 |
| Categoría | Web / API Security — Mass Assignment |
| Dificultad | Media |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: evaluación controlada de los mecanismos de autenticación y autorización de una API, identificación de Mass Assignment y verificación del impacto de una escalada vertical de privilegios en un CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 22 de diciembre de 2026 |
| Categoría de análisis | Seguridad de aplicaciones web / API Security / control de acceso |
| Dificultad y autor oficial del reto | No verificados |
| Entorno | Servicio HTTP del CTF, Windows PowerShell 5.1 y navegador Brave |
| Alcance | Instancia del reto indicada por los organizadores y cuenta temporal propia |
| Resultado histórico | Resuelto; la plataforma confirmó la aceptación de la flag |

## 1. Resumen ejecutivo

Se evaluó una API de laboratorio que gestionaba cuentas, perfiles y un recurso reservado a un rol superior. El enunciado indicaba que una cuenta ordinaria podía registrarse y modificar su perfil, pero no consultar el tablero de guardias.

La primera etapa estableció una línea base mediante una cuenta temporal propia. Se confirmó el registro, la consulta del perfil y la denegación HTTP 403 del recurso restringido. Después se verificó el funcionamiento normal de la personalización del perfil.

La evaluación aisló un atributo sensible relacionado con la autorización. Una actualización con el valor existente fue aceptada por el servidor; una segunda prueba controlada con un identificador de rol de auditoría sin privilegios administrativos demostró que el atributo podía modificarse. Una consulta posterior confirmó que el nuevo valor persistía en el perfil durante la sesión. El recurso restringido seguía devolviendo HTTP 403 con dicho valor de prueba.

A partir de las evidencias y las pistas oficiales del reto, identifiqué el rol privilegiado esperado. Completé por mi cuenta la verificación final del impacto dentro de la instancia autorizada: una modificación del atributo permitió que la misma cuenta consultara el recurso que anteriormente estaba restringido. Las consultas posteriores devolvieron HTTP 200 y una respuesta JSON con el contenido del tablero. La plataforma aceptó la flag.

El hallazgo principal se clasifica como Mass Assignment, específicamente una falla de autorización a nivel de propiedades del objeto. En este escenario, la modificación indebida de una propiedad de seguridad permitió una escalada vertical de privilegios y acceso a información reservada.

No se demostró robo o falsificación de tokens, acceso a cuentas de terceros, manipulación del administrador del sistema operativo, persistencia después de reinicios ni modificación de datos del tablero. El informe conserva la metodología y el impacto comprobado sin publicar credenciales, tokens, valores privilegiados, solicitudes completas de explotación ni el contenido narrativo de la solución.

## 2. Objetivos

- Mantener la evaluación dentro del alcance del CTF autorizado y utilizar una cuenta de prueba propia.
- Inventariar los endpoints y métodos HTTP expuestos por la documentación de la API.
- Distinguir autenticación, identidad de sesión y autorización.
- Establecer una línea base de acceso permitido y denegado.
- Comparar el comportamiento de atributos de personalización y atributos sensibles.
- Demostrar de forma gradual si un atributo de autorización admite modificaciones no destinadas a usuarios ordinarios.
- Determinar si el problema tiene consecuencias reales sobre la autorización de recursos protegidos.
- Clasificar el hallazgo mediante OWASP API Security Top 10 y CWE.
- Formular recomendaciones de diseño seguro, detección y pruebas de regresión.
- Registrar las evidencias, el grado de certeza y las limitaciones del ejercicio sin divulgar la solución completa.

## 3. Alcance, preservación e inventario de evidencias

A diferencia de los retos forenses anteriores, la evidencia principal de este ejercicio es dinámica: solicitudes y respuestas de una API en funcionamiento, no un archivo original descargado que pueda examinarse de forma aislada.

El alcance se limitó al servicio y a la autorización indicados en el enunciado oficial del día 20. Se creó una cuenta temporal exclusiva del laboratorio, se emplearon los endpoints documentados y no se realizaron pruebas contra otros usuarios ni servicios. La dirección de conexión específica se omite en esta versión orientada al portafolio.

### Evidencias conservadas

| Identificador | Evidencia | Finalidad |
|---|---|---|
| EV-01 | Captura del enunciado y de la documentación de la API | Contexto y alcance funcional |
| EV-02 | Salida del registro de cuenta, con nombres de campos de respuesta | Verificar la autenticación inicial evitando exponer el token |
| EV-03 | Consulta del perfil y primera respuesta HTTP 403 | Línea base de autorización |
| EV-04 | Actualización de un atributo de personalización y lectura posterior | Control positivo de funcionamiento normal |
| EV-05 | Solicitud controlada sobre el atributo de rol sin cambiar su valor | Indicio del procesamiento de una propiedad sensible |
| EV-06 | Cambio a un valor de auditoría y consulta posterior | Prueba de integridad del atributo |
| EV-07 | Respuesta HTTP 403 con el rol de auditoría | Verificación de límites del impacto inicial |
| EV-08 | Capturas de pistas oficiales y confirmación del cambio de rol final | Evidencia de la decisión analítica y del resultado de la prueba |
| EV-09 | Respuestas HTTP 200 y estructura del objeto JSON restringido | Verificación del impacto de autorización |
| EV-10 | Captura de aceptación de la flag | Confirmación de resolución del reto |

Los valores privados del token y de la contraseña no se incluyen en el presente informe. Las solicitudes se autenticaron con la cabecera X-Token usando la variable de sesión mantenida en PowerShell. Las capturas muestran su utilización, pero no documentan su contenido interno.

El endpoint de conexión suministrado utilizaba HTTP. Se utilizaron credenciales únicas y desechables, sin reutilizar contraseñas personales. No se evaluó la disponibilidad de una alternativa HTTPS ni la configuración de transporte completa de los organizadores.

### Integridad y cadena de custodia

No se calculó un SHA-256 inicial y final de un archivo de evidencia original, porque no existía un único artefacto binario inicial equivalente a los de retos anteriores. Tampoco se registraron hashes de todas las capturas o exportaciones de tráfico HTTP durante el ejercicio.

El informe se sustenta en las capturas facilitadas y la confirmación registrada durante la sesión. No se recibió una captura de tráfico completa, código fuente del servidor, exportación de logs ni base de datos para una verificación independiente.

En una evaluación profesional sería recomendable conservar solicitudes y respuestas sanitizadas, sus fechas y horas, un identificador de caso, códigos de estado y una huella SHA-256 de cada exportación de evidencia. Los tokens y credenciales se deben excluir de los registros compartidos o proteger mediante controles de acceso.

## 4. Reconocimiento de la API e hipótesis iniciales

La conexión publicada no mostraba un panel web HTML convencional. Presentaba un objeto JSON con documentación básica de los endpoints disponibles. Esta observación permitió orientar el análisis hacia solicitudes HTTP directas, en vez de asumir que existía necesariamente una interfaz gráfica para cada función.

| Método | Endpoint | Función documentada |
|---|---|---|
| POST | /api/registro | Registro de una cuenta con usuario y contraseña |
| GET | /api/perfil | Consulta del perfil de la cuenta autenticada |
| POST | /api/perfil | Modificación del perfil de la cuenta autenticada |
| GET | /api/turnos | Consulta de un tablero reservado a un rol superior |

Se observó que la autenticación de los endpoints protegidos se gestionaba mediante una cabecera X-Token. El formato interno, la generación y la firma del token no fueron objeto de análisis.

### Hipótesis de trabajo

| Hipótesis | Evidencia necesaria |
|---|---|
| Control de acceso vertical incorrecto | Acceso a una función de mayor privilegio desde una cuenta ordinaria |
| Mass Assignment | Aceptación y modificación de propiedades que el usuario no debería controlar |
| BOLA / IDOR | Acceso indebido a objetos pertenecientes a otras identidades |
| Deficiencia en autenticación o sesiones | Uso o aceptación indebida de credenciales o tokens |

El enunciado orientaba especialmente hacia autorización vertical y gestión de atributos del perfil. No se consideró confirmada una vulnerabilidad de autenticación, BOLA o IDOR simplemente por encontrarse una API con funciones protegidas.

### Diferencias fundamentales

- **Autenticación:** comprueba la identidad de quien realiza una solicitud.
- **Autorización:** determina qué recursos, operaciones y propiedades puede utilizar esa identidad.
- **Autorización vertical:** separa funciones de acuerdo con el nivel de privilegios asignado.
- **Autorización a nivel de propiedades:** determina qué campos de un objeto puede leer o modificar cada usuario.

En este caso, la pregunta principal fue si el usuario ordinario podía modificar una propiedad interna de autorización que el sistema debía gestionar de manera independiente del perfil editable.

## 5. Establecimiento de una línea base de seguridad

Se creó una cuenta de laboratorio con un identificador único y una contraseña temporal. La respuesta del registro mostraba tres campos: token, rol y mensaje. Solo se listaron los nombres de los campos y se consultó el rol asignado, manteniendo el token privado.

El sistema asignó inicialmente el rol ordinario previsto por el escenario.

La posterior consulta autenticada del perfil mostró cuatro propiedades:

| Propiedad | Clasificación funcional |
|---|---|
| usuario | Identidad de la cuenta |
| rol | Atributo de seguridad y autorización |
| nombre_festivo | Atributo de personalización |
| nota | Atributo de perfil |

Se efectuó una prueba negativa de autorización con la cuenta registrada. El recurso reservado devolvió HTTP 403.

| Prueba | Resultado observado | Evaluación |
|---|---|---|
| Registro de cuenta temporal | Correcto | PASS |
| Consulta del propio perfil | Correcta | PASS |
| Rol inicial ordinario | Confirmado | PASS |
| Consulta del recurso reservado | HTTP 403 | PASS: rechazo esperado |

HTTP 403 indica que el servidor rechaza la solicitud al recurso. En este escenario, junto con la consulta exitosa del perfil mediante la misma sesión, el resultado es consistente con una denegación por autorización y no con una simple falta de autenticación.

Se mantuvo esta respuesta como referencia para comparar las pruebas posteriores. No se probó si una sesión inexistente o inválida obtenía HTTP 401, ni se evaluaron las demás ramas de autenticación.

## 6. Evaluación controlada de atributos del perfil

### Control positivo: actualización legítima

Se modificó únicamente el nombre de personalización de la cuenta temporal. El servidor respondió indicando que había procesado el atributo nombre_festivo.

Una consulta posterior mostró que el nombre se había actualizado y que el rol ordinario y la nota conservaban sus valores previos.

| Propiedad | Resultado |
|---|---|
| usuario | Sin cambios observados |
| rol | Sin cambios observados |
| nombre_festivo | Actualización confirmada |
| nota | Sin cambios observados |

Esta comprobación validó que el endpoint de actualización del perfil funcionaba de manera normal. No bastaba por sí sola para demostrar ausencia o presencia de Mass Assignment.

### Primera prueba sobre una propiedad sensible

Se envió el atributo de autorización conservando su valor inicial. La API incluyó el nombre de dicha propiedad en el conjunto de atributos que informaba haber actualizado.

Dado que no se había cambiado efectivamente el valor, este resultado se consideró un indicio del procesamiento del campo, no una prueba suficiente de modificación persistente.

### Segunda prueba: valor de auditoría sin privilegios

Se utilizó un valor de auditoría no correspondiente al rol privilegiado requerido por el reto, limitado a la cuenta temporal propia. El servidor informó que había actualizado el atributo. Una solicitud independiente de consulta del perfil mostró el nuevo valor almacenado.

De esta forma se demostró que el cliente podía controlar un atributo relacionado con la autorización que debía estar protegido frente a usuarios ordinarios.

La consulta posterior del recurso restringido continuó devolviendo HTTP 403. Por tanto, aunque la integridad de la propiedad de seguridad estaba comprometida, todavía no se había demostrado una concesión efectiva de mayores privilegios.

| Comprobación | Resultado |
|---|---|
| Modificación de propiedad normal | PASS |
| Procesamiento de propiedad sensible | FAIL: propiedad aceptada |
| Modificación del valor de dicha propiedad | FAIL: cambio confirmado por lectura posterior |
| Acceso restringido con el valor de auditoría | HTTP 403 |
| Escalada efectiva en esta etapa | No demostrada |

La prueba se diseñó de manera gradual para separar la capacidad de modificar datos de autorización de sus consecuencias efectivas. No se introdujeron otros identificadores de usuario ni se aplicaron cambios a perfiles ajenos.

## 7. Confirmación del impacto y resolución del reto

Las pistas oficiales del desafío indicaban que el perfil almacenaba campos no necesariamente visibles en una interfaz y que el rol no debía ser controlable por su propietario. La documentación inicial de la API también identificaba el rol requerido para el tablero.

Relacioné estos elementos con las evidencias de la prueba controlada. Identifiqué el rol esperado y completé por mi cuenta la etapa final de validación del impacto dentro del laboratorio.

Las capturas proporcionadas muestran el siguiente resultado:

1. Una respuesta HTTP 403 anterior a la modificación final.
2. Una actualización del atributo de autorización en la propia cuenta.
3. Una consulta posterior del perfil que confirmó la asignación del rol privilegiado esperado.
4. Tres comprobaciones consecutivas que devolvieron HTTP 200 para el recurso previamente restringido.
5. Una consulta de la API que devolvió un objeto JSON con el tablero de guardias y datos del escenario.
6. Una captura de la plataforma donde se mostró la aceptación de la flag.

La misma variable de cabecera de sesión se utilizó en las solicitudes observadas. No se mostró una sustitución ni falsificación explícita de tokens. Esto respalda que la causa del cambio de acceso fue la modificación del estado de autorización, no una vulnerabilidad de autenticación demostrada.

El resultado HTTP 200 por sí solo no habría sido suficiente para confirmar la exposición del recurso: también podría representar un error devuelto con un código incorrecto o una respuesta vacía. La presencia del objeto JSON de tablero y la aceptación de la flag corroboraron el impacto observado.

### Evidencia de impacto

| Estado de la cuenta de prueba | Resultado de consulta del recurso |
|---|---|
| Rol ordinario asignado por el servidor | HTTP 403 |
| Rol de auditoría sin privilegios administrativos | HTTP 403 |
| Rol privilegiado obtenido mediante modificación del atributo sensible | HTTP 200; contenido del tablero recuperado |

La escalada vertical de privilegios y el acceso al recurso protegido quedaron verificados dentro del CTF. El texto de la nota, el contenido concreto del tablero, el valor privilegiado utilizado, la flag, la pieza del calendario y el comando completo de la prueba final se mantienen fuera de esta versión de portafolio.

No quedó documentado el comportamiento del cambio de rol después del reinicio anunciado del servicio. Tampoco se aportaron evidencias de restauración de la cuenta al finalizar. Por ello, la persistencia comprobada del cambio se limita a las consultas posteriores dentro de la misma sesión de laboratorio.

## 8. Registro formal del hallazgo WEB-01

| Campo | Detalle |
|---|---|
| ID | WEB-01 |
| Título | Modificación indebida de una propiedad sensible de autorización (Mass Assignment) |
| Componente afectado | Endpoint de actualización de perfil |
| Clasificación OWASP | API3:2023 — Broken Object Property Level Authorization |
| Clasificación CWE | CWE-915 — Improperly Controlled Modification of Dynamically-Determined Object Attributes |
| Impacto verificado | Escalada vertical de privilegios y lectura de un recurso reservado |
| Requisitos observados | Cuenta ordinaria de laboratorio y sesión válida |
| Severidad cualitativa | Alta, preliminar, considerando el impacto comprobado en el escenario |
| Resultado histórico | Confirmado dentro de la instancia del reto |

### Descripción y posible causa

Una cuenta ordinaria pudo enviar valores de una propiedad de autorización a través de una operación destinada a actualizar su perfil. El servidor aceptó el cambio y lo reflejó en una consulta posterior. Cuando se asignó el valor correspondiente al rol privilegiado, el recurso reservado pasó de denegar el acceso a devolver la información protegida.

La evidencia es compatible con una implementación que permite modificar propiedades sensibles sin aplicar una política de autorización a nivel de campo, por ejemplo, mediante una asignación poco restrictiva de atributos de entrada. No se dispone del código fuente para identificar una función concreta, ORM, framework, mecanismo de actualización o causa de implementación exacta.

### Clasificación técnica

OWASP API Security Top 10 de 2023 integra Mass Assignment en API3:2023, junto con otros problemas de autorización a nivel de propiedades. CWE-915 describe el control insuficiente de propiedades o atributos dinámicamente determinados por entradas externas.

El impacto en el acceso a una función reservada también guarda relación con el objetivo defensivo de API5:2023 (Broken Function Level Authorization). Sin embargo, el endpoint del tablero sí rechazó inicialmente a los roles no privilegiados, y el fallo principal observado fue el control de escritura del atributo utilizado por la política de autorización. No se contabiliza API5 como un segundo hallazgo independiente sin evidencia adicional.

No se demostró que fuera posible acceder a objetos de otros usuarios mediante cambios de identificadores (BOLA), ni que existiera una debilidad en la autenticación criptográfica del token.

### Evaluación de impacto

| Dimensión | Evidencia y alcance |
|---|---|
| Confidencialidad | Acceso confirmado a un recurso antes reservado |
| Integridad | Alteración confirmada del estado de autorización de la propia cuenta de prueba |
| Disponibilidad | No evaluada; no se observó un impacto de disponibilidad en el ejercicio |
| Acceso a datos de terceros | No demostrado; se trabajó únicamente sobre la cuenta de prueba y el recurso narrativo |
| Persistencia | Modificación observable en lecturas posteriores de la misma sesión; no comprobada tras reinicio |

Se propone severidad alta de forma cualitativa debido a la escalada y exposición observadas. No se calcula una puntuación CVSS numérica porque el alcance completo del rol, las operaciones adicionales, los límites de impacto y el diseño real del servicio no fueron evaluados.

La severidad del caso de laboratorio no constituye una afirmación sobre un sistema productivo ni sobre otros servicios de los organizadores.

## 9. Recomendaciones de seguridad y respuesta defensiva

### Prevención de Mass Assignment

| Control | Recomendación |
|---|---|
| Lista permitida de propiedades | Permitir explícitamente solo propiedades de personalización que el usuario esté autorizado a modificar |
| Separación de modelos | Utilizar esquemas de entrada específicos para la actualización de perfil, separados de los modelos internos de identidad y autorización |
| Validación | Rechazar o gestionar de manera segura campos no contemplados; validar estructura, tipo y límites de cada valor |
| Gestión administrativa de roles | Separar la modificación de privilegios de las funciones de personalización, exigir la autorización administrativa correspondiente y registrar cambios |
| Autorización en recursos protegidos | Verificar la identidad y el estado de autorización mediante fuentes confiables del servidor en cada operación restringida |
| Auditoría | Registrar actor, cuenta afectada, propiedad modificada, estado anterior y nuevo, resultado y hora, sin almacenar tokens secretos |
| Transporte | Proteger las sesiones y las credenciales mediante HTTPS en aplicaciones reales |

En una implementación segura no basta con ocultar controles de rol en la interfaz de usuario o comprobar roles exclusivamente en la página de destino. El servidor debe controlar de forma independiente quién puede asignarlos. La reducción de privilegios tampoco debe considerarse un sustituto de la protección del atributo.

### Detección desde Blue Team

Las señales que resultarían útiles en un entorno real incluyen:

- Solicitudes de actualización del perfil que contengan propiedades fuera del esquema permitido.
- Cambios en los atributos de autorización sin una acción administrativa registrada.
- Transiciones de acceso denegado a exitoso respecto de funciones sensibles, precedidas por cambios inesperados en propiedades de seguridad.
- Identidades que obtienen privilegios incompatibles con su historial de asignaciones.
- Acceso a información protegida después de cambios no aprobados en el modelo de roles.

Estas señales requieren correlación con registros de identidad, API, auditoría de cambios y políticas de autorización. Una respuesta HTTP 403 aislada no debe generar por sí sola una conclusión de acceso malicioso; tampoco una respuesta 200 es universalmente sospechosa.

### Matriz de validación de correcciones

| Caso de prueba | Resultado esperado en una implementación corregida |
|---|---|
| Usuario ordinario consulta su perfil | Permitido |
| Usuario ordinario actualiza una propiedad de personalización válida | Permitido; solo se modifica la propiedad autorizada |
| Usuario ordinario incluye el atributo interno de rol | Campo rechazado o ignorado conforme al contrato; el rol no cambia |
| Usuario ordinario incluye propiedades desconocidas | Rechazo o tratamiento restrictivo; sin cambios de estado no autorizados |
| Usuario ordinario solicita el recurso reservado | HTTP 403 según la política |
| Usuario con rol administrativo asignado por un mecanismo autorizado consulta el recurso | Permitido conforme a la política |
| Cambio de privilegios autorizado | Registro auditable y actualización coherente del estado de autorización |
| Sesión inválida o ausente | Rechazo conforme a la política de autenticación |

Esta matriz representa propuestas para una futura verificación defensiva; no se dispone de una versión corregida del servicio ni se ejecutaron estas pruebas de regresión.

## 10. Aprendizajes, evolución y áreas de mejora

### Aportes y aprendizajes propios

- Reconoció que la aplicación correspondía a una API HTTP con respuestas JSON en lugar de un panel gráfico convencional.
- Utilizó una cuenta temporal de laboratorio y mantuvo el token almacenado en variables sin publicarlo.
- Diferenció el funcionamiento normal del perfil de la evaluación de propiedades sensibles.
- Participó en la creación de una línea base de autorización con respuestas HTTP 403.
- Interpretó la confirmación de cambios que devolvía la API y verificó su almacenamiento mediante una segunda solicitud.
- Relacionó el nombre del rol requerido por la documentación del reto con la propiedad modificable.
- Completé por mi cuenta la comprobación final de impacto, comparé HTTP 403 y HTTP 200, interpreté la respuesta JSON y confirmé la aceptación de la flag.

La metodología de reconocimiento, las solicitudes de línea base, el análisis inicial de Mass Assignment y las pruebas con un valor de auditoría se desarrollaron con orientación de Nexo. La decisión final y la ejecución de la prueba que confirmó el impacto privilegiado fueron realizadas por el investigador, según su confirmación y las capturas aportadas.

### Áreas de mejora

| Concepto | Situación observada | Refuerzo recomendado |
|---|---|---|
| API HTTP y JSON | Comprensión inicial de los endpoints mediante su documentación | Practicar GET, POST, estructuras JSON, cabeceras, códigos de estado y registro de respuestas |
| Autenticación frente a autorización | Se estableció la diferencia mediante el token y la denegación HTTP 403 | Diseñar matrices de acceso por identidad, función, objeto y propiedad |
| Mass Assignment | La hipótesis se desarrolló con ayuda; se verificó la causa y el impacto por etapas | Estudiar esquemas de entrada, asignación de atributos, listas permitidas y política de escritura por campo |
| Escalada vertical | El valor de auditoría modificó la propiedad, pero no concedió acceso; el impacto final sí se confirmó | Distinguir alteración de un atributo sensible, cambio de autorización efectivo y exposición de datos |
| Evidencia HTTP | Se conservaron capturas, pero no exportaciones de solicitudes y respuestas con hashes | Crear un procedimiento de captura sanitizada, cronología y registro de integridad |
| Manejo de sesiones | Se utilizó una cuenta propia y no se compartieron valores secretos | Practicar expiración, revocación y consistencia de autorización sin manipular sesiones ajenas |
| Interpretación de resultados | El código HTTP 200 se corroboró posteriormente con el contenido | Evitar concluir exposición de información basándose únicamente en el código de estado |
| Cierre del laboratorio | La flag fue aceptada; no se documentó restauración de cuenta | Incluir retiro de cuentas o restauración autorizada cuando corresponda y registrar el resultado |

El ejercicio presentó interrupciones en la asistencia conversacional reportadas durante la sesión. No se atribuyeron a un fallo del servidor; las pruebas de laboratorio siguieron produciendo respuestas HTTP observables. El investigador mantuvo el objetivo de aprendizaje y finalizó el reto por su cuenta.

La evolución destacada es su capacidad de integrar indicios previos, validar una hipótesis de manera autónoma y aportar evidencia suficiente para demostrar el impacto de una debilidad de control de acceso.

## 11. Limitaciones y conclusión

### Limitaciones

- Se trabajó sobre una instancia efímera de CTF y una cuenta temporal propia; no se evaluaron otros sistemas ni otras identidades.
- La información particular del reto procede de las capturas registradas durante la sesión; no se dispone del código fuente ni de trazas completas para una comprobación independiente.
- No se registraron hashes de todas las capturas y respuestas; no se afirma una preservación criptográfica completa de estas evidencias dinámicas.
- No se analizó el formato interno ni la robustez del token, ni se demostró falsificación, robo o modificación de sesiones.
- No se evaluaron BOLA, acceso a otras cuentas, alcance completo del rol, operaciones de escritura adicionales ni impacto sobre disponibilidad.
- No se comprobó la persistencia de los cambios tras reiniciar el servicio ni se documentó la restauración final de la cuenta.
- No se asigna una puntuación CVSS numérica por falta de datos suficientes para una evaluación formal.
- No se publican el destino activo del reto, las credenciales, tokens, payload final, valores privilegiados, flag, pieza o contenido narrativo del tablero.

### Conclusión

El día 20 permitió identificar y confirmar una vulnerabilidad de Mass Assignment en una API de laboratorio. La cuenta ordinaria pudo modificar una propiedad de seguridad desde una función destinada a actualizar su perfil.

La línea base HTTP 403, el cambio a un valor de auditoría sin acceso adicional y la etapa final de verificación permitieron diferenciar un fallo de integridad de atributos de una escalada efectiva. Confirmé por cuenta propia que el recurso reservado pasó a estar disponible mediante HTTP 200 y recuperó un contenido válido para el desafío. La aceptación de la flag verificó su resolución.

Desde una perspectiva Blue Team, el caso demuestra la importancia de proteger las propiedades internas del modelo de autorización en el servidor y de correlacionar cambios de estado con accesos a recursos sensibles. La recomendación principal consiste en aplicar autorización explícita sobre cada atributo, separar la administración de privilegios de la personalización y verificar los controles mediante una matriz de pruebas de regresión.

### Referencias técnicas consultadas

- [OWASP API3:2023 — Broken Object Property Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/)
- [OWASP API5:2023 — Broken Function Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa5-broken-function-level-authorization/)
- [MITRE CWE-915 — Improperly Controlled Modification of Dynamically-Determined Object Attributes](https://cwe.mitre.org/data/definitions/915.html)

Las referencias se utilizaron para clasificar el hallazgo y fundamentar las recomendaciones de diseño defensivo. Los resultados particulares corresponden exclusivamente a las evidencias del laboratorio.

---

*Documento elaborado para el registro de aprendizaje y el portafolio técnico de Fabián Fallas Mena. Ejercicio realizado en un entorno CTF autorizado. Se preserva la privacidad de las credenciales y del contenido del reto, sin publicar una solución lista para ejecutar.*

## Flujo de análisis (esquema conceptual)

```mermaid
flowchart LR
    A[Cuenta de laboratorio] --> B[Consultar línea base]
    B --> C[Evaluar integridad de atributos]
    C --> D[Correlacionar autorización e impacto]
    D --> E[Documentar control y remediación]
```

*La captura original de la sesión se conserva fuera de la edición pública para evitar mostrar información de autenticación.*

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
