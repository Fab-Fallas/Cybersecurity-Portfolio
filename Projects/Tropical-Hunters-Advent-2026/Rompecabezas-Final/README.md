# Rompecabezas final — Epílogo

[← Índice de laboratorios](../README.md) · [English overview](../README.en.md)

Cada laboratorio del calendario entregó una pieza narrativa. Las 24 piezas, ordenadas según su día, permiten formar la contraseña usada para el epílogo.

## Mecanismo estudiado

- Derivación de clave mediante **scrypt**.
- Descifrado autenticado mediante **AES-256-GCM**.
- Normalización de la frase, sal, nonce y etiqueta de autenticación.

El [script de estudio](descifrar.py) se conserva para documentar el trabajo técnico. Requiere el archivo original `epilogo.enc` obtenido de forma autorizada, colocado junto al script, además de la frase que el participante haya recuperado por su cuenta. El archivo cifrado, las piezas y el mensaje final no se incluyen en esta edición.

La documentación del trabajo original reporta la resolución del rompecabezas. No se ha repetido el descifrado durante la preparación de esta edición.

[Alcance y atribución](../NOTICE.md) · [Guía de scripts](../docs/SCRIPTS.md)
