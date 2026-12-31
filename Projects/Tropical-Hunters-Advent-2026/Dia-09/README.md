# Día 09 — El muñeco que llama a casa

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 09/24 |
| Categoría | Reverse Engineering / Java |
| Dificultad | Fácil |
| Puntuación | 100 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## 1. Información general

- **Identificador del caso:** TH-009.

- **Nombre:** El muñeco que llama a casa.

- **Categoría:** Reverse Engineering / Static Analysis.

- **Evidencia:** MunecoParlante.jar.

- **Herramientas:** Windows PowerShell, TAR, Eclipse Temurin JDK 17 y
  javap.

- **Estado:** Resuelto y validado.

- **Integridad de la evidencia:** PASS.

## 2. Objetivo de la investigación

Analizar una aplicación Java asociada a un muñeco parlante, cuyo
funcionamiento aparentemente legítimo coincide temporalmente con la
aparición de tráfico de red inusual.

Los objetivos específicos fueron:

- Identificar la estructura interna de la aplicación.

- Determinar su punto de entrada.

- Analizar el comportamiento del código compilado.

- Identificar posibles comunicaciones externas.

- Recuperar configuraciones e información oculta.

- Identificar posibles indicadores de compromiso.

- Preservar la integridad de la evidencia original.

Se seleccionó una metodología de análisis estático, evitando ejecutar el
programa sospechoso.

## 3. Identificación y preservación de la evidencia

| **Parámetro**           | **Valor**          |
|-------------------------|--------------------|
| Archivo original        | MunecoParlante.jar |
| Tamaño                  | 2.270 bytes        |
| Formato                 | Java Archive (JAR) |
| Algoritmo de integridad | SHA256             |
| Metodología             | Análisis estático  |

**SHA256 inicial:**

7617AF899D670E927AE515AD42000CE4BD64A59A67ED33AFB84F12A88DAF1A5E

Comandos utilizados:

```powershell
Get-Item .\MunecoParlante.jar |

Select-Object Name, Length

Get-FileHash .\MunecoParlante.jar -Algorithm SHA256

Format-Hex .\MunecoParlante.jar |

Select-Object -First 2
```

La evidencia presentó la firma hexadecimal:

50 4B 03 04

Esta firma corresponde a un contenedor ZIP, consistente con la
estructura interna del formato JAR.

## 4. Hipótesis iniciales

A partir del escenario se plantearon las siguientes posibilidades:

- Telemetría no documentada.

- Comunicaciones periódicas o beaconing.

- Exfiltración de información.

- Comunicación con infraestructura de Command and Control (C2).

- Funcionalidades ocultas dentro de la aplicación.

- Presencia de configuraciones ofuscadas.

La existencia de tráfico inusual se consideró un indicio de actividad
sospechosa, pero no evidencia suficiente para confirmar un ataque.

## 5. Inspección de la estructura interna

Se utilizó TAR para listar el contenido sin ejecutar la aplicación.

```powershell
tar -tvf .\MunecoParlante.jar
```

Se identificaron los siguientes archivos:

| **Archivo**          | **Tamaño**  | **Función aparente**    |
|----------------------|-------------|-------------------------|
| META-INF/MANIFEST.MF | 99 bytes    | Metadatos               |
| Config.class         | 1.308 bytes | Configuración compilada |
| MunecoParlante.class | 1.370 bytes | Clase principal         |

Estructura identificada:

MunecoParlante.jar

├── META-INF/

│ └── MANIFEST.MF

└── polo/

└── taller/

└── juguetes/

├── Config.class

└── MunecoParlante.class

![Inspección hexadecimal de la cabecera del archivo JAR.](capturas/Dia-09-03.webp)

*Inspección hexadecimal de la cabecera del archivo JAR.*

## 6. Análisis del manifiesto

Se inspeccionó el manifiesto directamente desde el contenedor.

```powershell
tar -xOf .\MunecoParlante.jar META-INF/MANIFEST.MF
```

Resultados:

| **Campo**        | **Valor**                           |
|------------------|-------------------------------------|
| Manifest-Version | 1.0                                 |
| Main-Class       | polo.taller.juguetes.MunecoParlante |
| Created-By       | 17 (Taller)                         |

El campo Main-Class permitió identificar el punto de entrada declarado
de la aplicación.

El campo Created-By sugiere la utilización de Java 17 durante la
creación del archivo. No constituye evidencia suficiente para
identificar a su autor.

## 7. Preparación del entorno de análisis

Se instaló Eclipse Temurin JDK 17 mediante Winget.

```powershell
winget install --id EclipseAdoptium.Temurin.17.JDK --exact

Inicialmente, PowerShell no reconoció el comando javap después de la
instalación.
```

La incidencia fue resuelta reiniciando la terminal, permitiendo
actualizar las variables de entorno disponibles en la sesión.

Se verificó la instalación mediante:

```powershell
javap -version

La herramienta javap permite desensamblar archivos Java compilados sin
ejecutar el programa analizado.
```

## 8. Análisis de la clase principal

Se realizó el desensamblado mediante:

```powershell
javap -c -p -classpath .\MunecoParlante.jar
polo.taller.juguetes.MunecoParlante
```

Se identificaron los siguientes componentes:

- Constructor privado.

- Método principal main().

- Arreglo estático FRASES.

- Bloque de inicialización estática.

### 8.1 Comportamiento identificado

El método main() realiza las siguientes operaciones:

1.  Inicializa un generador de números aleatorios.

2.  Imprime el encabezado de la aplicación.

3.  Inicializa un contador en cero.

4.  Selecciona aleatoriamente una frase del arreglo.

5.  Imprime la frase seleccionada.

6.  Incrementa el contador.

7.  Repite el procedimiento hasta alcanzar tres iteraciones.

El arreglo FRASES contiene seis mensajes navideños.

Se determinó que la aplicación muestra tres frases aleatorias por
ejecución, además de su encabezado.

### 8.2 Interpretación del bytecode

| **Instrucción** | **Función**                                      |
|-----------------|--------------------------------------------------|
| ldc             | Cargar una constante                             |
| getstatic       | Obtener un campo estático                        |
| invokevirtual   | Invocar un método de instancia                   |
| iconst_0        | Cargar el valor cero                             |
| istore          | Almacenar un entero                              |
| iload           | Recuperar un entero                              |
| if_icmpge       | Comparar enteros y realizar un salto condicional |
| iinc            | Incrementar una variable                         |
| goto            | Realizar un salto incondicional                  |
| return          | Finalizar un método                              |

### 8.3 Hallazgos de seguridad

| **Indicador**                       | **Resultado** |
|-------------------------------------|---------------|
| Comunicaciones de red               | No observadas |
| Direcciones IP                      | No observadas |
| Dominios externos                   | No observados |
| Ejecución de comandos               | No observada  |
| Referencias directas a Config.class | No observadas |
| Funcionalidad de saludo             | Identificada  |

La clase principal presenta un comportamiento aparentemente legítimo.

No se identificaron referencias directas a la clase Config, lo cual
motivó su análisis independiente.

## 9. Análisis de Config.class

Se ejecutó:

```powershell
javap -c -p -classpath .\MunecoParlante.jar polo.taller.juguetes.Config
```

Se identificaron los siguientes elementos:

| **Elemento** | **Función**                     |
|--------------|---------------------------------|
| LLAVE        | Constante asociada a la clave   |
| DATOS        | Arreglo de cadenas ofuscadas    |
| cargar()     | Método de recuperación de datos |
| static {}    | Inicialización de las cadenas   |

El método cargar() contiene la constante:

jojojo_navidad

También se identificaron seis cadenas representadas mediante caracteres
hexadecimales.

La presencia de una clave fija y operaciones binarias permitió formular
la hipótesis de un mecanismo de ofuscación reversible.

## 10. Identificación del algoritmo de ofuscación

Mediante el análisis del bytecode se identificaron las siguientes
instrucciones:

| **Instrucción**  | **Función**                       |
|------------------|-----------------------------------|
| String.getBytes  | Convertir la clave en bytes       |
| String.substring | Extraer pares de caracteres       |
| Integer.parseInt | Interpretar valores hexadecimales |
| irem             | Calcular el resto de una división |
| baload           | Recuperar un byte del arreglo     |
| ixor             | Aplicar una operación XOR         |
| i2b              | Convertir el resultado a byte     |
| bastore          | Almacenar el byte resultante      |
| areturn          | Devolver el arreglo resultante    |

La instrucción ixor, ubicada en el offset 88 del método cargar(),
permitió identificar el mecanismo utilizado.

Se determinó que las cadenas fueron transformadas mediante XOR con una
clave repetitiva y posteriormente representadas en hexadecimal.

## 11. Fundamentos de XOR

XOR es una operación lógica que devuelve uno cuando los bits comparados
son diferentes y cero cuando son iguales.

| **Bit A** | **Bit B** | **XOR** |
|-----------|-----------|---------|
| 0         | 0         | 0       |
| 0         | 1         | 1       |
| 1         | 0         | 1       |
| 1         | 1         | 0       |

La operación es reversible mediante la aplicación de la misma clave.

### 11.1 Comprobación manual

Primer byte de los datos: 09.

Primer byte de la clave: 6A, correspondiente al carácter j.

Dato: 00001001

Clave: 01101010

--------

Resultado: 01100011

El resultado corresponde al hexadecimal 63, equivalente al carácter c en
ASCII.

### 11.2 Repetición de la clave

El algoritmo utiliza el resto de la división entre la posición actual y
la longitud de la clave.

IndiceClave = Posicion % LongitudClave

Esto permite reutilizar la clave cuando la longitud de los datos supera
su tamaño.

La clave utilizada contiene 13 bytes.

## 12. Reconstrucción independiente del algoritmo

Se reconstruyó el procedimiento en PowerShell para recuperar los datos
sin ejecutar el JAR.

```powershell
$llave = [System.Text.Encoding]::UTF8.GetBytes("jojojo_navidad")

$datos = @(
    "095d575d5a5c715e4f4758574f525c555e5b59",
    "0200191b571b2d0f171f0c170e17470c5841060e2b",
    "1000040e504f1c2b2f223b2b20292f3d232c2b",
    "04001e0e504f3a02411b1ca7d00109004a1d0f1f301c1517490700000b4f040009073a4e00560a0512054a42474f26002c4e3504081208011900194f3431",
    "3e27110a0630321b0f130a0b3e08060e070e350e000d0005083b575717",
    "3a060f150b4f6f574e445d5e4110030a071f05"
)

foreach ($cadena in $datos) {
    $resultado = for ($i = 0; $i -lt $cadena.Length / 2; $i++) {
        $hex = $cadena.Substring($i * 2, 2)
        $byte = [Convert]::ToByte($hex, 16)
        [byte]($byte -bxor $llave[$i % $llave.Length])
    }

    [System.Text.Encoding]::UTF8.GetString([byte[]]$resultado)
}
```

El procedimiento reproduce las operaciones identificadas en el bytecode
original.

La recuperación de las seis cadenas fue validada satisfactoriamente.

## 13. Información recuperada

c2=203.0.113.66:443

host=traviesos-c2.lat

zona: CENTROAMERICA

nota: el muñeco reporta cada noche a casa -- Los Traviesos ^^

TH{REDACTED}

Pieza 09/24: *(redactado)*

| **Elemento**            | **Valor recuperado**         |
|-------------------------|------------------------------|
| Dirección IP            | 203.0.113.66                 |
| Puerto                  | 443                          |
| Dominio                 | traviesos-c2.lat             |
| Zona geográfica         | Centroamérica                |
| Frecuencia declarada    | Cada noche                   |
| Grupo mencionado        | Los Traviesos                |
| Técnica de ocultamiento | XOR repetitivo y hexadecimal |
| Clave                   | jojojo_navidad               |

## 14. Indicadores de compromiso potenciales

| **Tipo**             | **Indicador**      | **Clasificación**          |
|----------------------|--------------------|----------------------------|
| IPv4                 | 203.0.113.66       | Indicador estático         |
| Dominio              | traviesos-c2.lat   | Indicador estático         |
| Puerto TCP potencial | 443                | Parámetro de configuración |
| Archivo              | MunecoParlante.jar | Evidencia analizada        |
| Cadena               | jojojo_navidad     | Artefacto de ofuscación    |
| Cadena               | Los Traviesos      | Referencia narrativa       |

La dirección IP identificada pertenece al bloque 203.0.113.0/24,
denominado TEST-NET-3 y reservado para documentación según RFC 5737.

Por tanto, debe interpretarse dentro del contexto simulado del CTF.

Los indicadores recuperados no fueron utilizados para establecer
conexiones externas.

## 15. Evaluación del comportamiento sospechoso

La información recuperada contiene referencias explícitas a una posible
infraestructura C2 y a comunicaciones nocturnas.

Sin embargo, el análisis estático no identificó instrucciones que
establezcan conexiones de red en las clases examinadas.

Tampoco se identificaron llamadas directas al método Config.cargar()
desde el punto de entrada declarado.

| **Hipótesis**                    | **Resultado**                      |
|----------------------------------|------------------------------------|
| Existencia de información oculta | Confirmada                         |
| Utilización de XOR               | Confirmada                         |
| Configuración asociada a C2      | Confirmada como contenido estático |
| Comunicación nocturna            | Declarada, no verificada           |
| Beaconing real                   | No confirmado                      |
| Exfiltración de datos            | No confirmada                      |
| Ejecución de comandos remotos    | No confirmada                      |
| Identidad real del responsable   | No determinada                     |

La presencia de una configuración sospechosa no demuestra por sí sola
que la aplicación establezca comunicaciones externas.

## 16. Debilidades de seguridad identificadas

- Utilización de una clave fija incorporada en el código compilado.

- Ofuscación reversible mediante XOR.

- Almacenamiento de configuraciones sensibles dentro del ejecutable.

- Recuperación de información mediante análisis estático.

- Ausencia de separación entre la clave y los datos protegidos.

El mecanismo identificado dificulta la lectura superficial de las
cadenas, pero no proporciona una protección criptográfica robusta.

## 17. Correlación con investigaciones anteriores

Durante el Día 8 se recuperó un mapa de ruta que descartaba México como
destino y proporcionaba la siguiente pista:

«Más al sur, donde hace frío en el trópico».

En el presente desafío se recuperó una referencia explícita a
Centroamérica.

Ambos hallazgos son consistentes con la hipótesis de un destino ubicado
al sur de México.

No obstante, todavía no existe evidencia suficiente para determinar un
país o ubicación específica.

## 18. Resolución del desafío

**Flag recuperada:**

TH{REDACTED}

**Pieza 09/24:** *(redactado)*

**Validación en plataforma:** PASS.

Mensaje acumulado:

*(mensaje acumulado redactado — se revela al cerrar el calendario)*

## 19. Verificación final de integridad

Se calculó nuevamente el SHA256 de la evidencia original.

```powershell
Get-FileHash .\MunecoParlante.jar -Algorithm SHA256
```

**SHA256 final:**

7617AF899D670E927AE515AD42000CE4BD64A59A67ED33AFB84F12A88DAF1A5E

| **Control**                         | **Resultado** |
|-------------------------------------|---------------|
| Coincidencia de hashes              | PASS          |
| Integridad de la evidencia original | PASS          |
| Desensamblado de las clases         | PASS          |
| Identificación del algoritmo        | PASS          |
| Recuperación de las seis cadenas    | PASS          |
| Validación de la flag               | PASS          |
| Ejecución del software sospechoso   | No realizada  |
| Conexiones externas                 | No realizadas |

La coincidencia de los hashes confirma que no se detectaron
modificaciones en el contenido de la evidencia original.

## 20. Limitaciones de la investigación

- No se realizó análisis dinámico.

- No se dispuso de capturas de tráfico para corroborar las
  comunicaciones.

- No se confirmó la existencia de una infraestructura C2 operativa.

- No se verificó el protocolo asociado al puerto 443.

- No se confirmó la transmisión de información.

- No se determinó la identidad real del autor.

- No se realizó una reconstrucción completa del código fuente original.

- El script final de recuperación fue desarrollado con asistencia, como
  parte del proceso formativo.

## 21. Conclusión

La investigación permitió analizar estáticamente una aplicación Java,
identificar su punto de entrada, interpretar instrucciones de bytecode y
descubrir información oculta dentro de una clase secundaria.

Mediante ingeniería inversa se identificó un mecanismo de ofuscación
basado en XOR con una clave repetitiva incorporada en el programa.

La reconstrucción independiente del algoritmo permitió recuperar seis
cadenas, incluyendo una configuración asociada a C2, una referencia
geográfica, un mensaje oculto y la flag del desafío.

No se obtuvo evidencia suficiente para confirmar comunicaciones de red
reales ni exfiltración de información.

La totalidad del procedimiento se realizó sin ejecutar la aplicación
sospechosa y conservando la integridad de la evidencia original.

## 22. Competencias desarrolladas

- Análisis estático de software.

- Fundamentos de ingeniería inversa.

- Estructura de archivos JAR.

- Arquitectura básica de Java.

- Diferencias entre JDK, JVM y bytecode.

- Análisis de manifiestos Java.

- Identificación del punto de entrada.

- Desensamblado mediante javap.

- Interpretación de instrucciones JVM.

- Reconstrucción del flujo de ejecución.

- Identificación de bucles y condiciones.

- Análisis de flujo de datos.

- Identificación de técnicas de ofuscación.

- Operaciones binarias XOR.

- Conversión hexadecimal y UTF-8.

- Utilización del operador módulo.

- Reconstrucción de algoritmos.

- Automatización mediante PowerShell.

- Identificación de indicadores de compromiso potenciales.

- Fundamentos de Command and Control.

- Correlación de evidencia.

- Preservación de integridad.

- Resolución de incidencias de variables de entorno.

- Documentación técnica de hallazgos.

**Estado final del caso: CLOSED — PASS.**

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
