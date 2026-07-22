# Scripts de construcción

Los scripts utilizan únicamente módulos incluidos con Python 3; no requieren
instalar dependencias adicionales.

- `validate_library.py`: valida XML, SVG, conectores, cuadrícula, paquetes y hashes.
- `build_component.py`: genera uno o todos los archivos `.fzpz`.
- `build_catalog.py`: actualiza `CATALOG.md` desde los metadatos y archivos fuente.
- `build_library.py`: genera el `.fzb`, el `.fzbz` y `SHA256SUMS.txt`.
- `build_all.py`: ejecuta el proceso completo en el orden correcto.

Ejecute siempre los comandos desde la carpeta raíz del repositorio.
