# Día 24 — Operación Nochebuena

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 24/24 |
| Categoría | Seguridad web / SSRF |
| Dificultad | Difícil |
| Puntuación | 350 puntos (según el índice original) |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según la documentación de laboratorio; resultado no verificado nuevamente |

## 1. Resumen ejecutivo

El reto simuló un panel público de rutas que obtenía imágenes remotas mediante una función de vista previa. La investigación identificó una deficiencia de validación de destinos en el servidor, compatible con **Server-Side Request Forgery (SSRF)**. Según el registro original, la funcionalidad permitía que el servidor alcanzara un panel interno al que el cliente no tenía acceso directo.

Los mensajes de error revelaban detalles de la topología interna. La aplicación interna confiaba en el origen de red, en lugar de exigir una autorización propia para sus funciones sensibles. Esta combinación permitió demostrar el impacto del hallazgo mediante una modificación de estado dentro del entorno simulado.

El informe documenta la relación entre exposición de información, control de salida y autorización, sin reproducir las solicitudes operativas, credenciales, direcciones ni resultados reservados del reto.

## 2. Objetivos y alcance

- Examinar las superficies de entrada y salida de una API web de laboratorio.
- Diferenciar acceso directo del cliente y conexiones realizadas por el servidor.
- Evaluar si la función de vista previa impone restricciones de destino.
- Correlacionar la divulgación de topología y los controles de acceso internos.
- Formular recomendaciones de prevención, detección y validación de correcciones.

El alcance se limitó a la instancia autorizada del CTF. No se realizaron pruebas de producción.

## 3. Preservación e inventario de evidencias

| Evidencia referenciada | Uso | Disponibilidad en esta edición |
|---|---|---|
| Descripción original del write-up | Contexto y secuencia general del análisis | Resumida en este informe |
| Observaciones de la API pública | Identificación de superficie y controles | Documentadas; no se adjuntan trazas HTTP |
| Respuesta de error del servicio | Evaluación de la exposición de topología | Descrita sin host ni puerto |
| Resultado final de laboratorio | Validación comunicada de impacto | Sin captura de cierre ni flag |

No se conservan, en el material entregado para esta edición, capturas del día 24, trazas HTTP completas ni una huella de referencia para las respuestas. Por ello, los resultados se presentan como observaciones históricas del write-up original, no como una prueba repetida o una cadena de custodia formal.

## 4. Metodología de investigación

La investigación se organizó en cuatro etapas:

1. Reconocimiento del servicio público y revisión de las funciones disponibles.
2. Establecimiento del alcance de acceso de una sesión de invitado.
3. Evaluación controlada de la función de vista previa y correlación de los errores de red con el comportamiento del servidor.
4. Verificación del impacto de autorización y registro del resultado del entorno simulado.

### Flujo conceptual del hallazgo

```mermaid
flowchart LR
    A[Cliente de laboratorio] --> B[Función pública de vista previa]
    B --> C[Conexión saliente del servidor]
    C --> D[Servicio interno]
    D --> E[Función sensible]
    F[Validación de destino] -. Control insuficiente .-> C
    G[Autorización independiente] -. Control insuficiente .-> E
```

*Diagrama conceptual elaborado a partir de la documentación original. No representa una nueva prueba ni sustituye una captura de evidencia.*

## 5. Análisis y correlación de resultados

| Observación | Interpretación | Límite |
|---|---|---|
| La vista previa realizaba conexiones desde el servidor. | Existía una superficie de solicitudes salientes controlada por la entrada del cliente. | No se dispone del código del servidor para confirmar su implementación exacta. |
| Un error reveló detalles internos. | La respuesta exponía información útil para comprender la topología. | No demuestra por sí sola acceso autorizado. |
| La aplicación interna confiaba en la ubicación de red. | La separación de red no constituía un control suficiente de autorización. | No se evaluaron otros servicios ni permisos de producción. |
| Se observó una modificación del estado simulado. | El fallo produjo impacto de integridad dentro del reto. | No acredita compromiso del sistema operativo ni persistencia. |

## 6. Registro del hallazgo WEB-02

| Campo | Detalle |
|---|---|
| Clasificación | SSRF y autorización insuficiente en servicio interno |
| Activo | Función web de vista previa y panel interno simulado |
| Impacto observado | Acceso indirecto y modificación de estado en el laboratorio |
| Confidencialidad | Exposición de detalles internos mediante errores |
| Integridad | Modificación no prevista del estado protegido |
| Disponibilidad | No evaluada |
| Resultado histórico | Hallazgo documentado a partir del registro de resolución del CTF |

## 7. Recomendaciones de prevención

- Aplicar una lista de destinos permitidos, validar el esquema y limitar el protocolo de las solicitudes salientes.
- Imponer controles de red de salida que bloqueen destinos internos y servicios reservados cuando no sean necesarios.
- Validar redirecciones y el destino efectivo de cada conexión.
- Exigir autenticación y autorización independientes en las funciones internas sensibles.
- Evitar detalles de topología, hosts y puertos en mensajes de error enviados al cliente.
- Registrar datos técnicos de errores de manera segura dentro de la infraestructura.

## 8. Detección y respuesta Blue Team

| Telemetría | Señal de interés |
|---|---|
| Logs de la aplicación web | Solicitudes inusuales a funciones que obtienen recursos remotos |
| Proxy y firewall de salida | Accesos salientes hacia destinos internos no esperados |
| DNS | Resoluciones que no corresponden a los destinos autorizados |
| Auditoría de la API interna | Operaciones sensibles originadas por identidades o componentes no previstos |
| Registros de errores | Repetición de conexiones fallidas y divulgación de detalles internos |

Ante una alerta, preservar las trazas, correlacionar con identificadores y tiempos, determinar el alcance del impacto y aplicar controles de salida y autorización. No registrar credenciales ni contenido secreto en los sistemas de auditoría.

## 9. Matriz de validación de correcciones

| Control | Resultado esperado |
|---|---|
| Destino aprobado | La vista previa legítima funciona. |
| Destino no aprobado o interno | La conexión se deniega y se registra sin divulgar detalles. |
| Redirección a destino restringido | Se bloquea el destino efectivo. |
| Acceso interno sin autorización | Se deniega aunque la conexión provenga de la misma infraestructura. |
| Solicitud legítima autorizada | Se mantiene la funcionalidad prevista. |

Estos son criterios para una futura validación, no pruebas de corrección ya ejecutadas.

## 10. Aprendizajes y áreas de mejora

- Diferenciar la conectividad de red de la identidad y autorización de una solicitud.
- Reconocer el valor de los errores verbosos al analizar superficies de exposición.
- Correlacionar vulnerabilidades primarias con deficiencias de defensa en profundidad.
- Mejorar la conservación de solicitudes y respuestas sanitizadas en futuros laboratorios.

## 11. Limitaciones y conclusión

El resultado histórico indica una combinación de SSRF, divulgación de información y controles insuficientes en una API interna. La ausencia de trazas completas, capturas y código fuente impide repetir la verificación de forma independiente. El valor principal del caso es la conexión entre los hallazgos técnicos, su impacto y los controles defensivos aplicables.

El reto se documenta como un ejercicio autorizado de aprendizaje. El resultado y las piezas narrativas permanecen reservados.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
