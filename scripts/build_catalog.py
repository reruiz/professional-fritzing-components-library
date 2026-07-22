from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from common import ROOT, component_dir, component_entries, component_metadata, find_fzp, library_config, library_release_filename, sha256_file


def yes_no(value: bool) -> str:
    return "Sí" if value else "No"


def main() -> int:
    config = library_config()
    lines: list[str] = [
        "# Catálogo de componentes",
        "",
        "Este archivo es actualizado automáticamente por `scripts/build_catalog.py`.",
        "",
        "## Biblioteca completa",
        "",
        f"- **Nombre:** {config['name']}",
        f"- **Versión:** `{config['version']}`",
        f"- **Fritzing mínimo probado:** `{config['fritzing_version']}`",
        f"- **Archivo:** `releases/{library_release_filename(config)}`",
        "- **Verificaciones:** `releases/SHA256SUMS.txt`",
        "",
    ]

    for index, entry in enumerate(component_entries(enabled_only=False), start=1):
        path = component_dir(entry)
        meta = component_metadata(entry)
        fzp_root = ET.parse(find_fzp(path)).getroot()
        connector_count = len(fzp_root.findall("./connectors/connector"))
        views = fzp_root.find("./views")
        has_icon = views is not None and views.find("iconView") is not None
        has_breadboard = views is not None and views.find("breadboardView") is not None
        has_schematic = views is not None and views.find("schematicView") is not None
        has_pcb = views is not None and views.find("pcbView") is not None
        date = (fzp_root.findtext("date") or "No indicada").strip()
        status_map = {"stable": "Estable", "development": "En desarrollo", "deprecated": "Obsoleta"}
        category_map = {"dataloggers": "Datalogger", "sensors": "Sensor", "modems": "Módem", "batteries": "Batería"}
        status = status_map.get(str(meta.get("status", "unknown")).lower(), str(meta.get("status", "Desconocido")))
        category = category_map.get(str(meta.get("category", "")), str(meta.get("category", "No indicada")))
        enabled = bool(entry.get("enabled", False))
        release_path = path / "release" / str(meta["release_filename"])
        release_hash = sha256_file(release_path) if release_path.exists() else "No generado"
        rel_path = path.relative_to(ROOT).as_posix()
        lines.extend([
            f"## {index:03d} — {meta['manufacturer']} {meta['model']}",
            "",
            f"- **ID interno:** `{meta['id']}`",
            f"- **Categoría:** {category}",
            f"- **Fabricante:** {meta['manufacturer']}",
            f"- **Modelo:** {meta['model']}",
            f"- **Versión de la pieza:** `{meta['version']}`",
            f"- **Estado de la pieza:** {status}",
            f"- **Incluida en la biblioteca maestra:** {yes_no(enabled)}",
            "- **Estado comercial del equipo:** No evaluado por esta biblioteca",
            f"- **Conectores:** {connector_count}",
            f"- **Vista breadboard:** {yes_no(has_breadboard)}",
            f"- **Vista schematic:** {'Sí, alineada a cuadrícula de 0,1 in' if has_schematic else 'No'}",
            f"- **Vista icon:** {yes_no(has_icon)}",
            f"- **Vista PCB:** {yes_no(has_pcb)}",
            f"- **Simulación:** {'No' if meta.get('documentation_only') else 'No declarada'}",
            f"- **Uso principal:** {'Documentación profesional de conexiones' if meta.get('documentation_only') else 'No declarado'}",
            f"- **Fritzing mínimo probado:** `{meta['minimum_fritzing_version']}`",
            f"- **Última revisión de la pieza:** {date}",
            f"- **Pieza:** `{rel_path}/release/{meta['release_filename']}`",
            f"- **SHA-256 de la pieza:** `{release_hash}`",
            f"- **Fuente:** `{rel_path}/source/`",
            f"- **Manifiesto:** `{rel_path}/MANIFEST.md`",
            "",
        ])

    (ROOT / "CATALOG.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print("Catálogo:     CATALOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
