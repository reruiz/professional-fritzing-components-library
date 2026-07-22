from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from common import (
    ROOT,
    component_dir,
    component_entries,
    component_metadata,
    find_fzp,
    package_filename,
    sha256_file,
    source_files,
    write_deterministic_zip,
)


def validate_source(component_id: str) -> None:
    command = [sys.executable, str(ROOT / "scripts" / "validate_library.py"), "--component", component_id, "--source-only"]
    subprocess.run(command, cwd=ROOT, check=True)


def update_manifest(path: Path, meta: dict, package: Path, module_id: str) -> None:
    content = f"""# Manifiesto del componente

- **ID:** `{meta['id']}`
- **Fabricante:** {meta['manufacturer']}
- **Modelo:** {meta['model']}
- **Versión:** `{meta['version']}`
- **Archivo:** `{package.name}`
- **Module ID:** `{module_id}`
- **SHA-256:** `{sha256_file(package)}`
- **Estado:** `{meta['status']}`
- **Fritzing mínimo probado:** `{meta['minimum_fritzing_version']}`
- **Vista PCB:** No, pieza destinada a documentación de conexiones.

Este archivo es actualizado automáticamente por `scripts/build_component.py`.
"""
    (path / "MANIFEST.md").write_text(content, encoding="utf-8")


def build(entry: dict) -> Path:
    component_id = str(entry["id"])
    validate_source(component_id)
    path = component_dir(entry)
    meta = component_metadata(entry)
    fzp = find_fzp(path)
    module_id = ET.parse(fzp).getroot().get("moduleId") or ""
    output_name = package_filename(meta)
    local_output = path / "release" / output_name
    central_output = ROOT / "releases" / "individual-parts" / output_name
    files = {file.name: file for file in source_files(path)}
    write_deterministic_zip(local_output, files)
    central_output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(local_output, central_output)
    update_manifest(path, meta, local_output, module_id)
    print(f"Generado: {local_output.relative_to(ROOT)}")
    print(f"Copiado:  {central_output.relative_to(ROOT)}")
    return central_output


def main() -> int:
    parser = argparse.ArgumentParser(description="Construye uno o todos los paquetes .fzpz.")
    parser.add_argument("component", nargs="?", help="ID del componente. Omita para construir todos.")
    args = parser.parse_args()
    entries = component_entries(enabled_only=False)
    if args.component:
        entries = [entry for entry in entries if entry.get("id") == args.component]
        if not entries:
            print(f"Componente desconocido: {args.component}", file=sys.stderr)
            return 2
    for entry in entries:
        build(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
