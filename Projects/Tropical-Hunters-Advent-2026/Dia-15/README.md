# Día 15 — La carta de exigencias

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 15/24 |
| Categoría | Forense de documentos (PDF) |
| Dificultad | Media |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

> Write-up técnico con enfoque Blue Team: recuperación forense de una revisión anterior de un PDF y evaluación del riesgo de divulgación involuntaria de información en un entorno CTF autorizado.

| Campo | Detalle |
|---|---|
| Fecha de resolución | 21 de diciembre de 2026 |
| Categoría de análisis | Forense digital / análisis de documentos |
| Dificultad y autor oficial del reto | No verificados |
| Evidencia original | `exigencias.pdf` |
| Evidencia derivada | `exigencias_original.pdf` |
| Entorno | Windows, PowerShell, Python y pypdf |
| Resultado histórico | Resuelto; flag validada por la plataforma |

## 1. Resumen ejecutivo

Se investigó un documento PDF relacionado con la carta de exigencias del escenario de extorsión del día anterior. El enunciado señalaba un tamaño aparentemente superior al esperado y fechas de creación y modificación diferentes, lo cual motivó una hipótesis de conservación de una revisión anterior.

Se registró el SHA-256 del documento original y se inspeccionaron sus metadatos y estructura binaria. El análisis identificó dos marcadores de fin de archivo, dos referencias startxref y una entrada /Prev que enlazaba con la primera estructura de referencias. En conjunto, estas observaciones respaldaron la hipótesis de una actualización incremental.

Se reconstruyó una copia independiente de la revisión anterior mediante la extracción de sus bytes. La comparación del texto de ambas versiones confirmó que cierta información narrativa presente en la revisión recuperada ya no aparecía en la versión vigente.

La flag fue aceptada por la plataforma. El ejercicio demuestra que retirar información de la presentación visible de un PDF no necesariamente elimina los datos subyacentes de las revisiones conservadas, lo que puede provocar exposiciones accidentales de información.

## 2. Objetivos

- Preservar una referencia de integridad del PDF antes del análisis.
- Examinar metadatos sin asumir que prueban autoría o historial.
- Identificar estructuras internas compatibles con actualizaciones incrementales.
- Recuperar una revisión anterior sin modificar el archivo original.
- Comparar el contenido textual de ambas versiones.
- Registrar el hash de la evidencia reconstruida.
- Evaluar riesgos de fuga de información por redacción o sanitización inadecuada.

## 3. Preservación de evidencias

Antes de inspeccionar su contenido, se registraron el tamaño y SHA-256 de la evidencia mediante PowerShell.

```powershell
Get-FileHash .\exigencias.pdf -Algorithm SHA256
Get-Item .\exigencias.pdf | Select-Object Name, Length
```

| Evidencia | Estado y función |
|---|---|
| `exigencias.pdf` | Documento suministrado por el reto; 2.202 bytes. Entrada original de solo lectura |
| `exigencias_original.pdf` | Copia derivada correspondiente a la primera revisión recuperada |
| Capturas de PowerShell | Registro visual de hashes, metadatos, estructura interna y extracción textual |
| Captura de la plataforma | Confirmación de aceptación de la flag |

**SHA-256 inicial de exigencias.pdf (captura de trabajo):**

```text
DD55B9DF71021BCE6DF48F35058CC93E0BF2ECFBC055AF268AE77EF81F810FCE
```

El hash se registró como referencia para detectar cambios posteriores en el mismo archivo. No se contó con un hash oficial de comparación ni se recalculó el hash original al cierre. El documento no fue suministrado directamente para verificar sus bytes de manera independiente; la información procede de la captura registrada durante la sesión.

![Inventario de tamaño, huella y metadatos iniciales del PDF.](capturas/Dia-15-02.webp)

*Inventario de tamaño, huella y metadatos iniciales del PDF.*

## 4. Análisis inicial de metadatos y formulación de hipótesis

El enunciado indicaba una aparente discrepancia entre el tamaño del archivo y su contenido visible, así como una diferencia entre fechas de creación y modificación.

Se inspeccionaron los metadatos mediante pypdf, sin abrir el documento en un visor:

```powershell
python -c "from pypdf import PdfReader; r=PdfReader('exigencias.pdf'); print(r.metadata)"
```

| Campo | Valor declarado en el PDF |
|---|---|
| Título | Exigencias |
| Autor | elfo.temporal |
| Creador | Bloc de notas del taller |
| Productor | taller-pdf 1.0 |
| Creación | 06/12/2026, 21:45:00 UTC−6 |
| Modificación | 06/12/2026, 23:12:00 UTC−6 |
| Diferencia temporal | 1 hora y 27 minutos |

La fecha de creación equivale al 07/12/2026 a las 03:45 UTC y la de modificación al mismo día a las 05:12 UTC, según los desplazamientos declarados.

Observé correctamente que la separación entre las fechas no era especialmente grande. Esto no invalida una modificación, pero tampoco prueba que se conservara contenido anterior.

Aunque el nombre del autor declarado coincide con el investigado en retos precedentes, este dato es autodeclarado y potencialmente modificable. No atribuye por sí solo la creación del archivo a una identidad real.

**Hipótesis inicial:** el PDF podría contener información persistente de una revisión anterior debido a una actualización incremental. Alternativamente, el tamaño y los metadatos podrían explicarse por modificaciones normales de un documento sin conservación de datos recuperables.

## 5. Análisis de la estructura binaria

Se examinaron los bytes del PDF mediante Python y expresiones regulares. En particular, se buscaron las marcas %%EOF, los valores startxref y la entrada /Prev.

| Elemento | Función general |
|---|---|
| %%EOF | Marcador de fin del documento o de una revisión del PDF |
| startxref | Posición de la estructura de referencias cruzadas relevante |
| /Prev | Referencia hacia una estructura de referencias anterior, cuando está presente |

Se observaron los siguientes valores:

| Hallazgo | Resultado |
|---|---|
| Posición del primer %%EOF | 1.270 |
| Posición del segundo %%EOF | 2.196 |
| Primer valor startxref | 1.060 |
| Segundo valor startxref | 2.027 |
| Valor de /Prev | 1.060 |

Las posiciones se expresan como desplazamientos de bytes desde cero. Se obtuvieron mediante búsqueda estática en el archivo; no representan números de página.

La existencia de dos marcadores de finalización por sí sola no es concluyente, porque una coincidencia textual puede aparecer fuera de la estructura esperada. El vínculo /Prev con el primer startxref, junto con el orden de los marcadores y la recuperación exitosa posterior, constituye evidencia mucho más sólida de la actualización incremental en este documento.

![Comprobación de marcadores de fin de archivo en la estructura PDF.](capturas/Dia-15-03.webp)

*Comprobación de marcadores de fin de archivo en la estructura PDF.*

## 6. Interpretación de la actualización incremental

Una actualización incremental de un PDF puede añadir nuevos objetos y referencias al final del archivo en lugar de reescribir o eliminar toda la información anterior.

En el documento analizado, la relación lógica observada fue:

```text
Revisión anterior
    startxref: 1060
    %%EOF: 1270

Revisión vigente
    startxref: 2027
    /Prev: 1060
    %%EOF: 2196
```

La revisión vigente conserva un enlace hacia la estructura de referencias previa. Así, los objetos anteriores pueden permanecer físicamente disponibles aunque ya no aparezcan en el contenido que el lector presenta en su versión actual.

Este comportamiento puede ser legítimo para guardar modificaciones o mantener revisiones. El riesgo surge cuando se interpreta erróneamente el cambio visual como eliminación definitiva de información confidencial.

## 7. Recuperación estática de la revisión anterior

Se utilizó Python para leer los bytes de la evidencia y construir un derivado que finalizara en el primer marcador %%EOF. No se modificó el PDF de entrada.

El proceso fue:

1. Leer el documento original en modo binario.
2. Delimitar la primera revisión mediante las referencias y el primer EOF identificado.
3. Guardar los bytes correspondientes en un archivo independiente.
4. Agregar un carácter de salto de línea al final de la copia.
5. Extraer texto con pypdf para comprobar que la revisión resultante podía interpretarse.

La copia debía contener 1.275 bytes del prefijo original y un salto de línea añadido, es decir, 1.276 bytes según el procedimiento empleado. Su longitud final no se midió de manera independiente.

La copia no se presenta como una réplica byte a byte del documento histórico antes de la actualización: contiene un salto de línea añadido y no se dispone del archivo original de aquella fecha para contrastar sus hashes.

El PDF reconstruido pudo analizarse mediante pypdf sin ejecutar contenido activo ni abrirse en un visor. Se omite el comando específico de reconstrucción en este write-up, que está orientado a documentación y eventual portafolio, no a divulgar la resolución completa del reto.

## 8. Comparación de revisiones y validación

Se extrajo el texto de ambos archivos mediante la misma biblioteca y se contrastaron las salidas.

| Contenido visible | Revisión recuperada | Revisión vigente |
|---|---|---|
| Exigencias del rescate | Presente | Presente |
| Plazo narrativo de entrega | Presente | Presente |
| Pista adicional sobre la ubicación | Presente | Ausente |
| Flag del reto | Presente | Ausente |
| Pieza narrativa 15/24 | Presente | Ausente |
| Firma narrativa | Presente | Presente |

Las exigencias y el plazo se mantenían en ambas revisiones. La versión más reciente había dejado de mostrar una pista de ubicación, la flag y la pieza narrativa, pero la información seguía recuperable dentro de la evidencia original.

La comparación establece una diferencia real en el texto extraído. No permite demostrar una intención de ocultamiento específica ni identificar quién realizó la modificación.

La plataforma mostró la aceptación de la flag. La pista concreta de ubicación, la flag literal y la pieza narrativa se conservan de manera privada.

**SHA-256 del derivado exigencias_original.pdf (captura de trabajo):**

```text
5B3AEF6FE678307C8E827CDD1F0B8FC147D052884CC9F2DF6C12A2B9F3C7EBAB
```

El hash identifica el archivo reconstruido en esa ejecución y ofrece una referencia para futuras verificaciones. No demuestra que el derivado sea idéntico al primer PDF en su momento de creación ni confirma la autenticidad del contenido.

## 9. Aplicación en el mundo real: prevención de fugas de información

Un PDF puede conservar objetos, textos, anotaciones, metadatos o revisiones que no aparecen en su presentación visible. Esto resulta especialmente relevante al publicar informes internos o documentos que contienen datos sensibles.

La redacción visual por sí sola —por ejemplo, cubrir texto con una forma o retirar su representación de una revisión— no garantiza la eliminación de la información subyacente.

| Fase | Recomendación defensiva |
|---|---|
| Clasificación | Identificar información confidencial antes de compartir documentos |
| Sanitización | Aplicar herramientas de redacción/sanitización aprobadas que eliminen el contenido subyacente y las revisiones no deseadas |
| Validación | Inspeccionar el texto extraíble, información estructural, metadatos, adjuntos y objetos residuales del archivo destinado a publicación |
| Control de versiones | Conservar las evidencias originales en almacenamiento controlado; publicar una copia sanitizada independiente |
| Prevención | Revisar el flujo de publicación y capacitar a los usuarios sobre las limitaciones de la redacción meramente visual |
| Respuesta | Ante una exposición confirmada, preservar y evaluar las versiones distribuidas, determinar la información afectada y coordinar la respuesta según el procedimiento de la organización |

La sanitización no debe darse por demostrada únicamente porque el archivo se vea correctamente, tenga un único marcador de finalización o posea un hash distinto. Es necesario verificar específicamente que el contenido sensible no permanezca recuperable en la copia que se compartirá.

Estas recomendaciones describen buenas prácticas defensivas; no se realizaron acciones sobre documentos de terceros o infraestructura productiva.

## 10. Registro de aprendizaje y áreas de mejora

| Competencia | Desempeño observado | Refuerzo recomendado |
|---|---|---|
| Preservación de evidencia | Registró SHA-256 antes del análisis y tras recuperar el derivado | Repetir el hash del original al cierre y documentar cadena de custodia |
| Evaluación de metadatos | Comparó las fechas de creación y modificación | Diferenciar metadatos declarados de evidencias de autoría o historial |
| Análisis estructural de PDF | Utilizó comandos guiados para localizar EOF, startxref y /Prev | Practicar bloques, referencias y revisiones mediante archivos de laboratorio |
| Recuperación forense | Reconstruyó una revisión en un archivo separado | Documentar límites exactos, transformaciones añadidas y tamaño del derivado |
| Comparación de evidencias | Extrajo las dos versiones y corroboró la diferencia textual | Practicar comparación automatizada y revisión de elementos no textuales |
| Razonamiento Blue Team | Relacionó la recuperación con el riesgo de información eliminada solo visualmente | Reforzar el proceso de sanitización y validación de documentos |

**Progreso observado:** ya incorporo el hash inicial a mi rutina y no me limito a conseguir una flag; realicé la comparación adicional de revisiones para confirmar el hallazgo y registré el hash de la evidencia derivada.

## 11. Limitaciones y conclusión

Este write-up se fundamenta en las capturas de PowerShell compartidas, las extracciones textuales y la confirmación de plataforma. No se recibió el PDF original ni el derivado para verificar de forma independiente sus hashes, reproducir las operaciones o efectuar una validación integral de sus objetos y contenido activo. No se verificaron el número de páginas, la identidad del autor declarado ni la motivación de la modificación. La clasificación usada es descriptiva; no se verificaron la categoría oficial, dificultad o autor del reto.

La coincidencia entre /Prev y la primera referencia startxref, la estructura observada y la posibilidad de interpretar la revisión recuperada respaldan el diagnóstico de actualización incremental. La comparación de textos confirmó que determinada información ausente de la versión vigente seguía recuperable.

El reto fue completado y validado. Su valor principal para un analista Blue Team es aprender a inspeccionar la estructura subyacente de los documentos, preservar evidencias, distinguir resultados de inferencias y prevenir exposiciones de datos por sanitización inadecuada.

**Nota de publicación:** documento orientado al aprendizaje y al eventual portafolio técnico. Revisar las reglas del evento antes de publicar. No divulgar la flag, pieza narrativa, pista concreta ni procedimiento completo de resolución sin autorización.

---

## Nota sobre evidencias omitidas

Se omite exigencias_original.pdf: la revisión recuperada contiene la flag en su texto.

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
