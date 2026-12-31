# Registro de validación de la edición pública V1.0

[← Portafolio](../README.md)

## Alcance

Durante la preparación de esta edición se inspeccionó el ZIP de trabajo entregado por el autor. No se ejecutaron binarios de los retos, scripts de resolución, peticiones remotas ni el descifrado del epílogo.

| Comprobación | Resultado |
|---|---|
| Informes y estructura | 24 informes diarios + rompecabezas final |
| Capturas técnicas seleccionadas | 26 archivos originales, con referencias relativas en los informes |
| Scripts locales conservados | 8; comprobación estática de sintaxis Python |
| Evidencias de la fuente con SHA-256 coincidente | 20 archivos |
| Publicación de evidencias originales del organizador | No incluidas |
| Aceptación de retos en la plataforma | Resultados históricos del registro original; no reconfirmados |

## Comparación de SHA-256 del material original

Se calcularon huellas SHA-256 sobre los archivos presentes en la copia de trabajo y se buscaron coincidencias exactas de 64 caracteres hexadecimales en el informe de su día. Se encontraron **20 coincidencias** de archivos. Esto comprueba coincidencia con el valor documentado, no el origen, autenticidad, inmutabilidad durante toda la investigación ni la exactitud del resto de observaciones.

Los archivos identificados en esta tabla permanecen fuera de la versión pública.

| Día | Archivo de referencia | SHA-256 coincidente |
|---|---|---|
| Dia-04 | `receta_cifrada.txt` | `60c47363cb320546d3fc7a1ecd52444ae42756474f43c4ff3318557e8d303bad` |
| Dia-05 | `arbol.gif` | `7335620a2adc7ef04a20cd35195b45e6570c9cd598ec1ec27f38bcd61131d1ad` |
| Dia-06 | `dc_eventos.jsonl` | `c03a6d1cbbc707934e09df6d8664d6568f3ecc2e4dd90f18221036e45ead5917` |
| Dia-08 | `caja_sospechosa.zip` | `4502e223661573f772320f70bf82eeea38b383fb73a212ee0d005e60fd2ea78d` |
| Dia-09 | `MunecoParlante.jar` | `7617af899d670e927ae515ad42000ce4bd64a59a67ed33afb84f12a88daf1a5e` |
| Dia-10 | `radio_polo.wav` | `b2e10e2ff5fd25710f354fdb37ce3113a43f9210310d60929f0d1da982766f6c` |
| Dia-12 | `dns_sospechoso.csv` | `09e3fd69a5fce80059c15dcba999edb713406eb4684d4966a7125ca6b51cb3f1` |
| Dia-13 | `triage_alumbrado.zip` | `40804fd969e6d12ecd7833869d996c83d26acfc7d7ddc74ef10292c4e04a269d` |
| Dia-14 | `prueba_de_vida.png.carbon` | `3dd1c089bfcc497859f81ca8bd8f4c36491234659a6fc89592158c348c78c576` |
| Dia-15 | `exigencias.pdf` | `dd55b9df71021bce6df48f35058cc93e0bf2ecfbc055af268ae77ef81f810fce` |
| Dia-16 | `ordenes.txt` | `bbd8f56cc3b7c3df73924818444bab98ab8c2a9d5a9bfa5e69eee2d086e216e3` |
| Dia-17 | `baliza` | `2eb22373d00d772a7a10edd1e8a31bf30c44c2443e51245a0a988aa1d8d3dbb9` |
| Dia-17 | `bitacora.log.enc` | `8a07f4b7d1661fedd95f170b464c2cca60eb7171ae176ceeedf1afcc0533933f` |
| Dia-18 | `radio_polo_2.wav` | `6f390a7b4262009efc9132bdc515cdbe289bc82704d4c55946fe9179f28ab924` |
| Dia-19 | `beacon_recuperado.conf` | `fe7938cbf534091d5eb4948022bd04ccc3a020c5bddf3ac11f5aa2341f19ad85` |
| Dia-19 | `servidor_reparto.tar.gz` | `ece9ae993ee149b826b0e808a1297973f5124aa1ae1d6f8e1196af90aabd4790` |
| Dia-21 | `maquina-de-carbon` | `29b15cdd6b27bdc59ca3a2c18bf3f7db1e671180b13ea3c6d96f1eff0b8cab3f` |
| Dia-22 | `candado` | `54f911b44f901ffe34f157ac9659ed8d533074ddbe009e2e53fe8d8dffbd9a05` |
| Dia-23 | `ordenes.txt` | `3f23e213ffc738835a0bb7760605ba2e29e4e5afe21ca07ce8037cfc555479bd` |
| Dia-23 | `sobre.bin` | `d776f256eb0e1282718814fd3fa1623215743535889901c1af06f22f86b43360` |

Otros archivos de la copia de trabajo no tenían una huella coincidente registrada en su informe. No se clasificaron como alterados: la ausencia de referencia no permite esa conclusión. Los informes describen caso por caso las limitaciones de sus mediciones iniciales y finales. Algunas limitaciones relativas al acceso a archivos en los informes se refieren a la redacción histórica; la comparación posterior de esta edición no acredita una verificación independiente de todo el procedimiento ni subsana las omisiones de custodia inicial.

## Verificación del paquete público

El archivo [MANIFEST.sha256](../MANIFEST.sha256) contiene las huellas de los archivos de esta entrega, excepto el propio manifiesto. Desde la raíz del repositorio, en un sistema con GNU coreutils:

```bash
sha256sum -c MANIFEST.sha256
```

La comparación de las huellas verifica esta copia particular del portafolio, no las evidencias originales ni la plataforma CTF. El manifiesto es una fotografía de la versión V1.0, no una garantía criptográfica contra un reemplazo coordinado del archivo y su manifiesto.
