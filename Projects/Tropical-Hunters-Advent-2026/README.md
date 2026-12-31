# Adviento Tropical Hunters 2026 — Cybersecurity Portfolio

**Fabián Fallas Mena** · Ciberseguridad · Digital Forensics · Security Operations

[English overview](README.en.md) · [Índice completo](#índice-de-laboratorios) · [Alcance de publicación](NOTICE.md) · [Validación](docs/VALIDACION.md)

> Documentación profesional de 24 laboratorios de un calendario CTF autorizado y su rompecabezas final. Los casos simulan incidentes, deficiencias de seguridad y técnicas de análisis, con especial atención al razonamiento, la evidencia, el impacto y las medidas defensivas.

| Laboratorios documentados | Capturas técnicas seleccionadas | Scripts locales incluidos | Rompecabezas final |
|---:|---:|---:|---|
| **24** | **26** | **8** | Documentado |

**Estado histórico:** 24/24 laboratorios resueltos y rompecabezas final, según la documentación de trabajo del investigador. La edición pública no publica las flags ni equivale a una nueva verificación en la plataforma.

## Casos destacados

| Caso | Competencias y hallazgos |
|---|---|
| [Día 06 — Eventos de Windows](Dia-06/) | Correlación temporal, identificación de sesiones e investigación de registros de seguridad. |
| [Día 12 — DNS Tunneling](Dia-12/) | Análisis de red, reconstrucción de datos, indicadores y detección de patrones. |
| [Día 13 — Tareas programadas](Dia-13/) | Investigación de persistencia, revisión estática y correlación de fuentes. |
| [Día 17 — Ingeniería inversa](Dia-17/) | Identificación ELF, análisis estático en Ghidra y caracterización de una rutina criptográfica. |
| [Día 19 — Persistencia Linux](Dia-19/) | Investigación SSH, permisos, systemd, línea temporal y respuesta defensiva. |
| [Día 20 — Seguridad de API](Dia-20/) | Autenticación frente a autorización, integridad de atributos y evaluación del impacto. |
| [Día 23 — Análisis ECDSA](Dia-23/) | Correlación de firmas, evaluación de riesgos criptográficos y separación de material de clave. |

## Metodología

```mermaid
flowchart LR
    A[Preservar] --> B[Formular hipótesis]
    B --> C[Analizar y correlacionar]
    C --> D[Validar]
    D --> E[Documentar y recomendar]
```

Los informes distinguen hallazgos observados, hipótesis, resultados de laboratorio y limitaciones. Se registran hashes SHA-256 cuando están disponibles y, en los casos con medición inicial y final, se documenta la comparación. **No todos los casos disponen de una cadena de custodia completa, hashes de referencia o reproducción independiente.** Consulta la [validación de esta edición](docs/VALIDACION.md).

El trabajo incluye práctica autónoma y asistencia técnica guiada; los informes identifican la contribución propia y las áreas que requirieron orientación.

## Índice de laboratorios

| Día | Reto | Categoría | Dificultad | Puntos |
|---|---|---|---|---|
| [01](Dia-01/) | Tu aguinaldo está retenido | Misc / OSINT | Muy fácil | 50 |
| [02](Dia-02/) | Una carta de Santa... con faltas | Misc / Análisis de correo | Muy fácil | 50 |
| [03](Dia-03/) | La juguetería clonada | Forensics / Tráfico HTTP | Muy fácil | 50 |
| [04](Dia-04/) | La receta de galletas de Mamá Claus | Criptografía clásica | Fácil | 50 |
| [05](Dia-05/) | Las luces del árbol hablan | Misc / Codificación visual | Muy fácil | 50 |
| [06](Dia-06/) | ¿Quién borró la lista? | Forensics / Eventos de Windows | Fácil | 100 |
| [07](Dia-07/) | La USB del establo | Digital Forensics / File Carving | Fácil | 100 |
| [08](Dia-08/) | Regalo dentro de regalo | Digital Forensics / Password Security | Fácil | 100 |
| [09](Dia-09/) | El muñeco que llama a casa | Reverse Engineering / Java | Fácil | 100 |
| [10](Dia-10/) | Villancico con tonos | Misc / Señales (DTMF) | Fácil | 100 |
| [11](Dia-11/) | Invitación ajena a la posada | Web Security / IDOR | Fácil | 100 |
| [12](Dia-12/) | Susurros por DNS | Network Forensics / DNS Tunneling | Media | 150 |
| [13](Dia-13/) | El alumbrado se volvió loco | Forensics / Tareas programadas | Media | 200 |
| [14](Dia-14/) | Rescate en carbón | Criptografía aplicada / Forensics | Media | 100 |
| [15](Dia-15/) | La carta de exigencias | Forense de documentos (PDF) | Media | 100 |
| [16](Dia-16/) | Tres elfos, un mismo mensaje | Criptoanálisis / RSA (Håstad) | Media | 200 |
| [17](Dia-17/) | La nariz de Rodolfo | Reverse Engineering (ELF) / RC4 modificado | Media | 200 |
| [18](Dia-18/) | Una foto por radio | Forense multimedia / SSTV Robot36 | Media | 200 |
| [19](Dia-19/) | Llave ajena | Forense de Linux / Persistencia (systemd) | Media | 200 |
| [20](Dia-20/) | Jefe por un día | Web / API Security — Mass Assignment | Media | 100 |
| [21](Dia-21/) | La máquina de carbón | Pwn / Heap Overflow | Media | 200 |
| [22](Dia-22/) | El candado del trineo | Reverse Engineering — bytecode propio | Difícil | 350 |
| [23](Dia-23/) | El sobre lacrado | Crypto — ECDSA nonce reuse + AES-256-GCM | Difícil | 350 |
| [24](Dia-24/) | Operación Nochebuena | Web — SSRF | Difícil | 350 |
| [🧩](Rompecabezas-Final/) | Rompecabezas final — Epílogo | Criptografía (scrypt + AES-256-GCM) | — | — |

Las categorías, dificultades y puntuaciones provienen del índice del material de trabajo original; los informes conservan las salvedades cuando algún dato no se verificó.

## Herramientas y competencias

| Área | Herramientas y técnicas practicadas |
|---|---|
| DFIR | PowerShell, Autopsy, Ghidra, análisis de registros, formatos de archivo y preservación SHA-256. |
| Redes | Wireshark, DNS, HAR, HTTP y correlación de fuentes de telemetría. |
| Sistemas | Windows, Linux (WSL), SSH, tareas programadas y systemd. |
| Desarrollo y análisis | Python, PowerShell, Java bytecode, NumPy, SciPy, Matplotlib; análisis de ELF y JAR. |
| Seguridad de aplicaciones | IDOR, Mass Assignment, SSRF y seguridad de memoria; impacto y mitigaciones. |
| Criptografía | Cifrado clásico, XOR, RSA, ECDSA, AES-GCM, scrypt; evaluación de implementaciones. |

## Estructura y reproducción

```text
Dia-01/ ... Dia-24/
├── README.md              # Informe técnico
├── capturas/               # Capturas de proceso seleccionadas, cuando están disponibles
└── scripts/                # Código local de análisis, cuando aplica

Rompecabezas-Final/
docs/
├── SCRIPTS.md
└── VALIDACION.md
requirements.txt
NOTICE.md
LICENSE
MANIFEST.sha256
```

- [Guía de scripts y requisitos](docs/SCRIPTS.md)
- [Validación documental y técnica](docs/VALIDACION.md)
- [Licencia, atribución y condiciones de publicación](NOTICE.md)

## Publicación responsable

Esta edición prioriza el valor profesional y el enfoque defensivo. Se omiten evidencias originales, material descifrado, flags, piezas narrativas, credenciales de sesión, binarios del organizador, capturas completas de enunciados y código operativo directamente relacionado con una explotación remota. El material específico conservado fuera de esta edición no forma parte de este repositorio.

Los nombres, el relato y los retos pertenecen a sus respectivos autores. La licencia se aplica exclusivamente a las aportaciones originales del autor del portafolio que tenga derecho a licenciar. El uso de extractos y capturas técnicas está sujeto a las condiciones del evento.
