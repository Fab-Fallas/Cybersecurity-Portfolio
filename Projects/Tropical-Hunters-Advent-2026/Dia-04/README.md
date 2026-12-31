# Día 04 — La receta de galletas de Mamá Claus

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 04/24 |
| Categoría | Criptografía clásica |
| Dificultad | Fácil |
| Puntuación | 50 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

| **Campo**             | **Descripción**                         |
|-----------------------|-----------------------------------------|
| Investigador          | Fabián Fallas Mena                      |
| Reto                  | La receta de galletas de Mamá Claus     |
| Área técnica          | Criptografía clásica y análisis forense |
| Puntuación            | 50 puntos                               |
| Entorno de análisis   | Windows                                 |
| Herramienta principal | PowerShell                              |
| Evidencia             | receta_cifrada.txt                      |
| Estado                | Completado                              |
| Validación de flag    | Exitosa                                 |

## 2. Resumen ejecutivo

Se realizó una investigación sobre un supuesto acceso no autorizado al
respaldo del recetario del taller de Santa Claus.

La evidencia contenía una receta protegida mediante un mecanismo
criptográfico desconocido y una posible nota introducida por los
responsables del incidente.

Mediante el análisis del documento, la interpretación de pistas, la
aplicación de aritmética modular y el desarrollo de un descifrador en
PowerShell, se consiguió recuperar el contenido de la receta e
identificar información adicional relacionada con los incidentes
anteriores.

La flag fue validada correctamente por la plataforma. Asimismo, la
comparación de los hashes SHA-256 no mostró modificaciones en el
contenido de la evidencia entre las dos mediciones realizadas.

## 3. Objetivos de la investigación

- Identificar el mecanismo criptográfico utilizado.

- Determinar los parámetros necesarios para el descifrado.

- Desarrollar un procedimiento automatizado de recuperación.

- Identificar posibles alteraciones o información adicional.

- Correlacionar los hallazgos con incidentes anteriores.

- Verificar la integridad de la evidencia.

- Proponer controles preventivos, detectivos y de recuperación.

## 4. Hipótesis inicial

Inicialmente se consideró la posibilidad de un ataque de ransomware
debido a la presencia de información cifrada y al acceso no autorizado
al respaldo.

Sin embargo, tras analizar el enunciado, se identificó que el mecanismo
criptográfico había sido aplicado previamente por la propietaria de la
receta.

No se encontraron evidencias suficientes de una exigencia de rescate ni
de un cifrado malicioso realizado por el atacante.

Por lo tanto, se reformuló la hipótesis:

**Posible acceso no autorizado a un respaldo, con indicios de alteración
de información previamente protegida mediante criptografía clásica.**

Esta corrección permitió diferenciar una hipótesis inicial de una
conclusión respaldada por evidencias.

## 5. Preservación de la evidencia

Se utilizó el algoritmo SHA-256 para establecer una referencia de
integridad.

Comando ejecutado:

```powershell
Get-FileHash .\receta_cifrada.txt -Algorithm SHA256 |

Out-File .\hash_inicial.txt
```

Durante el procedimiento se produjo un error PathNotFound debido a la
omisión de la extensión .txt.

El error fue identificado y corregido.

**Limitación forense:** el primer hash se obtuvo después de una
inspección inicial del archivo. Por lo tanto, no permite demostrar
retrospectivamente su integridad desde el momento de adquisición.

![Registro de una incidencia de ruta durante el cálculo de integridad; evidencia de aprendizaje y corrección.](capturas/Dia-04-03.webp)

*Registro de una incidencia de ruta durante el cálculo de integridad; evidencia de aprendizaje y corrección.*

## 6. Inspección inicial

Se examinó el contenido mediante PowerShell, sin ejecutar archivos ni
modificar la evidencia original.

```powershell
Get-Content .\receta_cifrada.txt -Encoding UTF8
```

Durante la inspección se identificaron:

- Una carta introductoria en texto claro.

- Una sección con contenido cifrado.

- Conservación de espacios y signos de puntuación.

- Conservación de números y cantidades.

- Patrones compatibles con un cifrado de sustitución.

- Dos marcadores que delimitaban el bloque cifrado.

- Pistas relacionadas con operaciones matemáticas.

La carta mencionaba una máquina de escribir con dos ruedas: una
multiplicaba las letras y la otra las desplazaba.

También hacía referencia a cinco tazas de harina por cada ocho de
azúcar.

Estos elementos permitieron formular una hipótesis sobre el algoritmo y
sus parámetros.

## 7. Identificación del mecanismo criptográfico

El mecanismo identificado fue el cifrado afín (Affine Cipher), un
algoritmo clásico de sustitución monoalfabética.

La función de cifrado se representa mediante:

E(x) = (ax + b) mod m

Parámetros identificados:

| **Parámetro**           | **Valor** |
|-------------------------|-----------|
| Multiplicador (a)       | 5         |
| Desplazamiento (b)      | 8         |
| Tamaño del alfabeto (m) | 26        |
| Inverso multiplicativo  | 21        |

Para determinar el inverso multiplicativo se verificó la siguiente
operación:

5 × 21 = 105

105 mod 26 = 1

Por lo tanto, el inverso multiplicativo de 5 respecto al módulo 26 es
21.

La fórmula utilizada para recuperar el texto original fue:

D(y) = 21(y − 8) mod 26

## 8. Validación experimental

Antes de procesar toda la evidencia, se realizó una prueba controlada
utilizando el título de la receta.

Texto cifrado:

MILLCZIU XC BCVMWNPC XC LI INECLI

Resultado recuperado:

GALLETAS DE JENGIBRE DE LA ABUELA

La recuperación de un título coherente permitió validar
experimentalmente los parámetros criptográficos y el funcionamiento del
algoritmo.

## 9. Extracción del bloque cifrado

Para evitar transformar la carta introductoria, se extrajo únicamente la
sección cifrada.

Se cargó el archivo completo en memoria:

```powershell
$file = Get-Content .\receta_cifrada.txt -Raw -Encoding UTF8
```

Posteriormente, se utilizaron expresiones regulares para dividir el
contenido:

```powershell
$partes = $file -split '-+ INICIO DE LA FICHA -+|-+ FIN DE LA FICHA -+'
```

Se seleccionó el fragmento correspondiente a la receta:

```powershell
$cipher = $partes[1].Trim()
$cipher
```

Este procedimiento permitió aislar el contenido relevante sin modificar
el archivo original.

## 10. Desarrollo del descifrador en PowerShell

Se implementó un algoritmo para recorrer cada carácter y aplicar la
función de descifrado.

```powershell
$inverse = 21
$b = 8
$m = 26

$plain = foreach ($c in $cipher.ToCharArray()) {
    if ($c -cmatch '[A-Z]') {
        $base = 65
    }
    elseif ($c -cmatch '[a-z]') {
        $base = 97
    }
    else {
        $c
        continue
    }

    $y = [int]$c - $base
    $x = (($inverse * ($y - $b)) % $m + $m) % $m
    [char]($x + $base)
}

$result = -join $plain
$result
```

El algoritmo permitió:

- Procesar individualmente cada carácter.

- Diferenciar mayúsculas y minúsculas.

- Convertir caracteres a posiciones numéricas.

- Aplicar aritmética modular.

- Conservar espacios, números y signos de puntuación.

- Reconstruir el contenido en texto claro.

El procedimiento se realizó en memoria, preservando el contenido del
archivo original.

## 11. Hallazgos de la investigación

Se recuperó una receta coherente que incluía ingredientes, cantidades y
procedimiento de preparación.

Adicionalmente, se identificó una nota al margen:

¿Galletas? Prefiero tamales.

También se recuperó una firma:

Los Traviesos ^^

Esta firma coincide con elementos identificados durante investigaciones
anteriores del calendario.

La coincidencia permite establecer una posible correlación entre
incidentes, pero no constituye evidencia suficiente para atribuirlos
definitivamente a un mismo responsable.

## 12. Evidencias recuperadas — Registro privado

**Flag:**

TH{REDACTED}

**Pieza 04/24:**

*(valor redactado)*

**Validación:** flag aceptada correctamente por la plataforma.

Esta sección debe mantenerse privada mientras la competición permanezca
activa.

## 13. Evaluación de seguridad criptográfica

El cifrado afín no proporciona un nivel de seguridad adecuado para
proteger información empresarial actualmente.

Sobre un alfabeto de 26 letras existen:

- 12 multiplicadores válidos.

- 26 desplazamientos posibles.

- 312 combinaciones de claves.

Este espacio reducido permite realizar ataques de fuerza bruta con
recursos computacionales mínimos.

Además, al tratarse de una sustitución monoalfabética, conserva patrones
estadísticos del idioma, permitiendo aplicar técnicas de análisis de
frecuencias.

Para proteger información confidencial en entornos empresariales deben
utilizarse algoritmos modernos, como AES, mediante implementaciones
confiables y una adecuada gestión de claves.

## 14. Verificación final de integridad

Se calculó nuevamente el hash SHA-256 de la evidencia:

```powershell
Get-FileHash .\receta_cifrada.txt -Algorithm SHA256 |

Out-File .\hash_final.txt
```

Se visualizaron ambas mediciones:

```powershell
Get-Content .\hash_inicial.txt

Get-Content .\hash_final.txt
```

Hash inicial:

60C47363CB320546D3FC7A1ECD52444AE42756474F43C4FF3318557E8D303BAD

Hash final:

60C47363CB320546D3FC7A1ECD52444AE42756474F43C4FF3318557E8D303BAD

| **Verificación**                    | **Resultado** |
|-------------------------------------|---------------|
| Algoritmo                           | SHA-256       |
| Coincidencia de hashes              | Correcta      |
| Cambios detectados entre mediciones | Ninguno       |
| Resultado de integridad             | PASS          |

La coincidencia permite establecer que no se detectaron modificaciones
en el contenido entre ambas mediciones.

Sin embargo, no permite garantizar que la receta recuperada sea idéntica
a la existente antes del incidente.

Para determinarlo sería necesario disponer de una copia histórica
confiable, un hash previo al incidente o un historial de versiones
verificable.

## 15. Recomendaciones de seguridad

**Controles preventivos**

- Implementar autenticación multifactor (MFA).

- Adoptar una arquitectura Zero Trust.

- Aplicar el principio de mínimo privilegio.

- Implementar controles de acceso basados en roles.

- Segmentar la infraestructura de respaldos.

- Separar las cuentas administrativas de las cuentas de uso cotidiano.

- Utilizar mecanismos criptográficos modernos.

**Controles detectivos**

- Implementar sistemas IDS/IPS.

- Implementar File Integrity Monitoring (FIM).

- Centralizar registros mediante un SIEM, como Splunk.

- Configurar auditorías de acceso y modificación de archivos.

- Generar alertas ante cambios no autorizados.

- Conservar registros históricos protegidos contra manipulación.

**Controles de recuperación**

- Implementar respaldos inmutables.

- Mantener un historial de versiones.

- Aplicar la estrategia de respaldo 3-2-1-1-0.

- Realizar pruebas periódicas de restauración.

- Verificar la integridad de los respaldos.

- Establecer procedimientos de recuperación ante incidentes.

## 16. Registro de errores y oportunidades de mejora

| **Error o dificultad**                                  | **Aprendizaje obtenido**                                         |
|---------------------------------------------------------|------------------------------------------------------------------|
| Clasificación inicial como ransomware                   | Evitar conclusiones sin evidencias suficientes.                  |
| Confusión entre el inverso multiplicativo y su producto | Diferenciar el inverso 21 del resultado 105.                     |
| Propuesta de división convencional                      | Comprender las particularidades de la aritmética modular.        |
| Omisión recurrente de la extensión .txt                 | Verificar rutas y nombres de archivos.                           |
| Uso de -split sobre una cadena manual                   | Identificar correctamente la variable que contiene la evidencia. |
| Dificultad para construir expresiones regulares         | Practicar patrones, separadores y extracción de información.     |
| Desconocimiento del espacio de claves                   | Comprender la viabilidad de ataques de fuerza bruta.             |
| Obtención tardía del hash inicial                       | Priorizar la preservación antes de la inspección.                |

Se observó una mejora en la resolución autónoma de errores,
especialmente al identificar y corregir el problema relacionado con la
extensión del archivo durante la verificación final.

## 17. Competencias desarrolladas

- Análisis forense de archivos de texto.

- Formulación y validación de hipótesis.

- Reconocimiento de cifrados clásicos.

- Cifrado afín y sustitución monoalfabética.

- Aritmética modular.

- Inverso multiplicativo.

- Automatización mediante PowerShell.

- Extracción de información mediante expresiones regulares.

- Manipulación de cadenas y arreglos.

- Verificación de integridad mediante SHA-256.

- Análisis de espacios de claves.

- Correlación de incidentes.

- Diseño de controles de seguridad.

- Protección y recuperación de respaldos.

## 18. Conclusión

La investigación permitió recuperar satisfactoriamente el contenido
cifrado mediante la identificación del mecanismo criptográfico y la
implementación de un descifrador en PowerShell.

Se consiguió validar la hipótesis inicial sobre el cifrado afín,
recuperar información adicional, identificar una posible relación con
incidentes anteriores y obtener la cuarta pieza del calendario.

El ejercicio reforzó la importancia de distinguir entre la recuperación
de información y la demostración de su integridad histórica.

También permitió comprender las limitaciones de los cifrados clásicos y
la necesidad de implementar controles de seguridad en profundidad para
proteger los respaldos empresariales.

**Resultado final: reto completado, flag validada e integridad entre
mediciones verificada.**

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
