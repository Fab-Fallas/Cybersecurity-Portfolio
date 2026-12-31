# Guía de scripts de análisis local

[← Portafolio](../README.md)

Los scripts incluidos se conservaron a partir del material de trabajo original. Se usan para análisis de archivos locales y no requieren conectarse a una instancia del CTF. No se incluyen las evidencias de los organizadores. Obtén los archivos únicamente desde una fuente autorizada y trabaja sobre una copia, fuera del repositorio o en una copia local excluida de Git.

## Entorno

Se utilizaron Windows, PowerShell, WSL y Python en los ejercicios originales. Para instalar las dependencias de los scripts incluidos:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
```

Activa el entorno virtual conforme a tu sistema operativo antes de instalar. Las dependencias no están fijadas a versiones; esta edición verificó sintaxis, no instalación ni ejecución. Algunas operaciones de los informes usan otras herramientas (por ejemplo, pypdf, Wireshark, Ghidra o Autopsy), que no son dependencias de los scripts publicados.

## Inventario

| Script | Propósito | Entrada original necesaria |
|---|---|---|
| [D10 — analizador_audio.py](../Dia-10/scripts/analizador_audio.py) | Análisis temporal y espectral | WAV autorizado |
| [D10 — decodificador_dtmf.py](../Dia-10/scripts/decodificador_dtmf.py) | Procesamiento de señales DTMF | WAV autorizado |
| [D12 — analisis_dns.py](../Dia-12/scripts/analisis_dns.py) | Correlación y reconstrucción de fragmentos locales | CSV autorizado; el script espera el archivo junto a sí |
| [D16 — analisis_rsa.py](../Dia-16/scripts/analisis_rsa.py) | Análisis de parámetros RSA | Archivo de órdenes autorizado |
| [D18 — analizar_vis.py](../Dia-18/scripts/analizar_vis.py) | Caracterización de señal SSTV | WAV autorizado |
| [D18 — decodificar_robot36.py](../Dia-18/scripts/decodificar_robot36.py) | Reconstrucción local de imagen Robot 36 | WAV autorizado; admite ruta de entrada |
| [D19 — analizar_config.py](../Dia-19/scripts/analizar_config.py) | Inspección del contenido de un respaldo local | TAR.GZ autorizado |
| [Epílogo — descifrar.py](../Rompecabezas-Final/descifrar.py) | Estudio de derivación de clave y cifrado autenticado | Epílogo autorizado colocado junto al script y frase obtenida por el participante |

Los scripts históricos pueden esperar nombres concretos y rutas relativas. Revisa su código antes de utilizarlos. Si un análisis genera datos recuperados, mantenlos fuera del repositorio y no publiques sus resultados reservados.

Se conservaron fuera de esta edición los scripts con claves específicas del reto, datos de referencia completos o instrucciones de explotación remota. No se modificaron los scripts restantes para presentarlos como nuevas soluciones.
