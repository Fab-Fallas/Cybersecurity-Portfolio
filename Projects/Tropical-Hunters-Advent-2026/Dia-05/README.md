# Día 05 — Las luces del árbol hablan

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

| Campo | Detalle |
|---|---|
| Evento | Adviento Tropical Hunters 2026 |
| Día | 05/24 |
| Categoría | Misc / Codificación visual |
| Dificultad | Muy fácil |
| Puntuación | 50 puntos |
| Investigador | Fabián Fallas Mena |
| Estado | Resuelto según el registro de laboratorio; flag reservada |

---

## Contexto del caso

**Tropical Hunters | Advent CTF 2026**

| Campo | Detalle |
| --- | --- |
| Autor del reto | nightwing |
| Evidencia | `arbol.gif` |
| Entorno | Windows, PowerShell, Python 3.14.7 y Pillow |
| Resultado histórico | Resuelto y validado en la plataforma |

## 1. Resumen ejecutivo

El taller de Santa reportó un comportamiento anómalo en las luces de su árbol: las bombillas se encendían y apagaban en un orden aparentemente irregular. Se proporcionó una animación GIF para determinar si el patrón transmitía un mensaje y, de ser así, recuperar su contenido.

Mediante análisis de fotogramas, inspección de píxeles RGB y automatización con Python, se identificó que las ocho bombillas representaban los ocho bits de un byte. La reconstrucción de los bytes de los 64 fotogramas permitió recuperar un mensaje en ASCII, la flag del reto y una pieza del rompecabezas final.

El ejercicio simuló el análisis de una señal visual en un escenario de posible manipulación de un dispositivo IoT. El mensaje recuperado está confirmado; la intrusión en un dispositivo real, su mecanismo y la identidad efectiva de un atacante no se demostraron mediante esta evidencia.

## 2. Objetivos

- Preservar la integridad del archivo original mediante SHA-256.
- Identificar las características de la animación y el patrón de iluminación.
- Evaluar posibles mecanismos de codificación antes de seleccionar una técnica.
- Extraer y convertir los estados de las bombillas mediante análisis estático.
- Recuperar el mensaje, la flag y la pieza narrativa.
- Documentar hallazgos y limitaciones sin atribuir actividad maliciosa sin evidencia suficiente.

## 3. Preservación de la evidencia

Se trabajó en Windows con una copia local de la evidencia, sin ejecutar contenido procedente del reto. La lectura del GIF se realizó con Pillow.

Comando de PowerShell utilizado para calcular el hash:

```powershell
Get-FileHash -Path .\arbol.gif -Algorithm SHA256
```

| Verificación | Resultado |
| --- | --- |
| SHA-256 inicial | `7335620A2ADC7EF04A20CD35195B45E6570C9CD598EC1EC27F38BCD61131D1AD` |
| SHA-256 final | `7335620A2ADC7EF04A20CD35195B45E6570C9CD598EC1EC27F38BCD61131D1AD` |
| Integridad | Coincidente |

La coincidencia documentada de ambos hashes indica que no se detectaron modificaciones en el contenido del archivo durante el análisis. No demuestra por sí sola su autenticidad ni su procedencia.

![Registro SHA-256 del GIF antes del análisis de fotogramas.](capturas/Dia-05-03.webp)

*Registro SHA-256 del GIF antes del análisis de fotogramas.*

## 4. Análisis inicial y formulación de hipótesis

Inicialmente consideré que el patrón podía estar relacionado con **código Morse**, debido a las transiciones entre bombillas encendidas y apagadas y la posibilidad de representar puntos y rayas mediante duraciones diferentes.

Sin embargo, el GIF presentaba 64 fotogramas y ocho bombillas simultáneas. No identifiqué un patrón temporal evidente que respaldara la hipótesis del Morse. La estructura de ocho estados simultáneos sugería más directamente una representación binaria de ocho bits.

La hipótesis que guiaba la siguiente fase fue:

- Bombilla apagada: `0`.
- Bombilla encendida: `1`.
- Cada fotograma: un byte (ocho bits).
- Cada byte: un carácter de texto si su valor correspondía a ASCII.

Esta hipótesis se validó posteriormente mediante los resultados de la decodificación, no únicamente por la apariencia de la imagen.

## 5. Inspección de la estructura del GIF

Se utilizó Python con Pillow para consultar el formato, la resolución, la cantidad de fotogramas y el modo de color.

```python
from PIL import Image

img = Image.open("arbol.gif")

print(img.format)
print(img.size)
print(img.n_frames)
print(img.mode)
```

Resultados observados:

| Propiedad | Valor |
| --- | --- |
| Formato | GIF |
| Resolución | 480 × 270 píxeles |
| Fotogramas | 64 |
| Modo de color inicial | P (paleta indexada) |
| Bombillas por fotograma | 8 |

El modo `P` representa colores mediante índices de una paleta. Para comparar directamente los canales rojo, verde y azul, fue necesario convertir cada fotograma a modo `RGB`.

La operación `img.seek(i)` cambia el fotograma activo dentro de la animación; no selecciona una bombilla.

## 6. Extracción de los estados de las bombillas

### 6.1. Coordenadas de muestreo

Las ocho bombillas estaban alineadas horizontalmente, por lo que se identificaron las siguientes coordenadas de referencia:

```text
Y = 175
X = 95, 135, 175, 215, 255, 295, 335, 375
```

La separación horizontal era constante, de 40 píxeles. Esto permitió automatizar el recorrido con:

```python
range(95, 376, 40)
```

En Python, el límite superior de `range()` es exclusivo. Por eso se utilizó 376 en lugar de 375: el último centro debía estar incluido.

### 6.2. Clasificación por color RGB

En lugar de definir un color distinto para cada bombilla encendida, identifiqué el color común que tenían cuando estaban apagadas:

```text
RGB(60, 60, 66)
```

La estrategia simplificó la clasificación: cualquier estado suficientemente próximo a ese color se interpretaba como apagado, y los restantes como encendido.

Se empleó un margen de tolerancia de ±10 unidades por canal:

```python
def is_off(rgb):
    r, g, b = rgb
    return (
        abs(r - 60) <= 10
        and abs(g - 60) <= 10
        and abs(b - 66) <= 10
    )
```

Por ejemplo, `(62, 65, 70)` se clasifica como apagado, mientras que `(255, 230, 80)` se clasifica como encendido.

### 6.3. Validación de un fotograma

La siguiente muestra RGB se obtuvo durante el ejercicio:

| Bombilla | Coordenada X | RGB observado | Bit |
| --- | ---: | --- | :---: |
| 1 | 95 | (60, 60, 66) | 0 |
| 2 | 135 | (255, 230, 80) | 1 |
| 3 | 175 | (60, 60, 66) | 0 |
| 4 | 215 | (60, 60, 66) | 0 |
| 5 | 255 | (255, 60, 60) | 1 |
| 6 | 295 | (60, 60, 66) | 0 |
| 7 | 335 | (80, 170, 255) | 1 |
| 8 | 375 | (120, 255, 120) | 1 |

La lectura de izquierda a derecha produjo:

```text
Binario: 01001011
Decimal: 75
ASCII:   K
```

El valor obtenido es consistente con la primera letra del mensaje recuperado. El ejemplo también ilustra por qué no era necesario distinguir entre los distintos colores de iluminación: todos representaban el estado activo.

## 7. Automatización con Python

Se diseñó un algoritmo con dos bucles anidados:

1. El bucle exterior selecciona cada uno de los 64 fotogramas.
2. Se reinicia la cadena `bits` al comenzar cada fotograma.
3. El bucle interior lee las ocho coordenadas y agrega un bit por bombilla.
4. Al terminar el bucle interior, se convierte la secuencia binaria a decimal y después a un carácter.
5. Se agrega el carácter a la variable acumuladora `mensaje`.
6. Una vez analizados todos los fotogramas, se imprime el mensaje completo.

### Código de extracción

La siguiente versión reúne la función de clasificación y el bucle final que se observaron en las capturas del ejercicio; añade únicamente la apertura y el cierre del archivo para poder utilizarla como script independiente.

```python
from PIL import Image

def is_off(rgb):
    r, g, b = rgb
    return (
        abs(r - 60) <= 10
        and abs(g - 60) <= 10
        and abs(b - 66) <= 10
    )

with Image.open("arbol.gif") as img:
    mensaje = ""

    for i in range(64):
        img.seek(i)
        frame = img.convert("RGB")
        bits = ""

        for x in range(95, 376, 40):
            rgb = frame.getpixel((x, 175))

            if is_off(rgb):
                bits += "0"
            else:
                bits += "1"

        decimal = int(bits, 2)
        caracter = chr(decimal)
        mensaje += caracter

    print(mensaje)
```

Para reproducirlo, guardar el código en `decode.py` junto a la evidencia del reto y ejecutarlo en un entorno Python con Pillow instalado:

```powershell
python -m pip install pillow
python .\decode.py
```

### Flujo lógico

```mermaid
flowchart TD
    A[GIF original] --> B[Seleccionar fotograma]
    B --> C[Convertir a RGB]
    C --> D[Reiniciar bits]
    D --> E[Leer pixel de cada bombilla]
    E --> F[Clasificar estado: 0 o 1]
    F --> G{Ocho bits completos?}
    G -->|No| E
    G -->|Si| H[Binario a decimal a caracter]
    H --> I[Agregar caracter al mensaje]
    I --> J{Quedan fotogramas?}
    J -->|Si| B
    J -->|No| K[Imprimir mensaje]
```

## 8. Resultados y validación

La ejecución registrada durante el laboratorio produjo:

```text
KRAMPUS ESTUVO AQUI | TH{REDACTED} | Pieza 05/24: *(redactado)*
```

| Elemento | Resultado |
| --- | --- |
| Mensaje | `KRAMPUS ESTUVO AQUI` |
| Flag | `TH{REDACTED}` |
| Pieza 05/24 | *(redactado)* |
| Estado de la plataforma | Ya resolviste este reto |
| Integridad del GIF | SHA-256 inicial y final coincidentes |

La recuperación de un mensaje coherente y la aceptación de la flag en la plataforma respaldaron la hipótesis binario-ASCII.

El nombre Krampus aparece en el contenido recuperado. Se trata de una pista narrativa del CTF, no de una atribución técnica de identidad.

## 9. Interpretación desde ciberseguridad

El reto demuestra cómo un medio aparentemente ordinario puede transportar información mediante cambios visuales que no parecen texto a primera vista.

La representación implementada corresponde a una **codificación mediante estados visuales**, no a cifrado criptográfico. No se identificó una clave secreta: el contenido se recuperó al interpretar los estados de las bombillas en el orden correcto.

En un entorno IoT real, una alteración no explicada del comportamiento de un dispositivo justificaría una investigación adicional. Sería necesario revisar registros, configuraciones, firmware, cambios autorizados y actividad de red antes de confirmar una intrusión y su posible alcance.

### Controles defensivos aplicables a un escenario real

- Mantener un inventario de dispositivos IoT y sus configuraciones autorizadas.
- Segmentar los dispositivos de la red corporativa y limitar su comunicación.
- Restringir el acceso administrativo y aplicar actualizaciones de firmware autenticadas.
- Registrar cambios de configuración y supervisar comportamientos anómalos.
- Preservar evidencia y correlacionar eventos antes de atribuir un incidente.

Estos controles son recomendaciones generales; la evidencia del reto no demuestra que alguno de ellos estuviera ausente.

## 10. Errores, correcciones y aprendizajes

| Punto de mejora | Corrección aplicada | Aprendizaje |
| --- | --- | --- |
| Hipótesis inicial de Morse | Observé la estructura de ocho bombillas y contrasté la hipótesis con una representación binaria. | Una hipótesis inicial debe validarse con datos. |
| Familiaridad limitada con píxeles y RGB | Inspeccioné los colores de las bombillas y establecí un valor de referencia. | Separar las propiedades relevantes de las que no afectan el resultado. |
| Confusión entre fotograma y bombilla | Asocié `img.seek(i)` con el bucle exterior y las coordenadas X con el interior. | Comprender el significado de cada índice antes de programar. |
| Límite de `range()` | Utilicé 376 como límite exclusivo para incluir la coordenada 375. | Evitar errores de límites (off-by-one). |
| Manejo de variables acumuladoras | Reinicié `bits` por fotograma y acumulé caracteres en `mensaje`, sin sobrescribirlo. | Distinguir variables temporales de acumuladores globales al recorrido. |
| Conversión e impresión del resultado | Convertí los bits después del bucle interior e imprimí al finalizar el exterior. | La indentación y el momento de cada operación determinan la lógica del algoritmo. |

Uno de los retos personales fue retomar la lógica de programación después de un tiempo sin practicar. En lugar de partir de un script completamente resuelto, construí el algoritmo de forma progresiva: primero identifiqué el patrón, después las coordenadas y los colores, y finalmente la estructura de los bucles con orientación durante el proceso.

### Limitaciones y mejoras futuras

- El script final utiliza un solo píxel central por bombilla, con tolerancia RGB. Aunque consideré muestrear una región para evitar errores, esa mejora no se implementó en la solución original.
- En imágenes con ruido, desplazamientos o compresión, sería más robusto muestrear varios píxeles por bombilla y usar una mediana o una decisión por mayoría.
- El número de fotogramas y las coordenadas son específicos de esta evidencia; un decodificador general debería validar dimensiones y número de bombillas, y recorrer `img.n_frames`.
- No se inspeccionaron firmware, registros de autenticación ni tráfico del supuesto dispositivo IoT. El análisis se limitó al GIF.
- La reconstrucción documental se basa en las capturas y notas del laboratorio. El GIF original no está disponible en esta sesión para una nueva ejecución o verificación independiente.

## 11. Conclusión

El Día 05 permitió aplicar análisis de imágenes, preservación de evidencia, interpretación de datos binarios y automatización mediante Python. La hipótesis final fue validada por el mensaje recuperado y la aceptación de la flag.

El principal aprendizaje no fue únicamente obtener la respuesta, sino comprender cómo formular una hipótesis, utilizar los datos observados para confirmarla y transformar esa lógica en un procedimiento repetible.

**Competencias demostradas:** análisis forense básico de archivos, integridad SHA-256, Python y Pillow, manipulación de imágenes RGB, razonamiento binario, ASCII, bucles anidados, automatización y documentación técnica.

---

*Write-up de un laboratorio educativo de Tropical Hunters. Las afirmaciones sobre ataques o dispositivos se limitan a la evidencia disponible. Antes de publicarlo en un repositorio público, comprobar las reglas del evento sobre divulgación de soluciones y flags.*

---

> **Nota de publicación:** las flags, piezas narrativas, credenciales, materiales específicos de resolución y evidencias originales del reto se conservan fuera de esta edición pública. Los nombres y hashes recogidos en el informe describen el trabajo de laboratorio; no implican que los archivos originales estén adjuntos. Las capturas técnicas seleccionadas son registros históricos y pueden mostrar el alias de la cuenta local de trabajo. No se publican capturas completas del enunciado ni pantallas de validación final. [Alcance y atribución](../NOTICE.md).
