from __future__ import annotations

import argparse
import csv
import math
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from common import (
    ROOT,
    component_dir,
    component_entries,
    component_metadata,
    find_fzp,
    library_config,
    library_fzb_archive_name,
    library_release_filename,
    local_name,
    package_filename,
    parse_inches,
    sha256_file,
    source_files,
    svg_elements_by_id,
)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.ok: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def success(self, message: str) -> None:
        self.ok.append(message)


def expected_svg_archive_name(kind: str, image_ref: str) -> str:
    return f"svg.{kind}.{Path(image_ref).name}"


def is_grid_aligned(value: float, step: float, tolerance: float = 1e-6) -> bool:
    return math.isclose(value / step, round(value / step), abs_tol=tolerance)


def validate_schematic_grid(path: Path, connector_ids: list[str], report: Report, label: str) -> None:
    root = ET.parse(path).getroot()
    width_in = parse_inches(root.get("width"))
    view_box = [float(value) for value in (root.get("viewBox") or "").split()]
    if width_in is None or len(view_box) != 4:
        report.warning(f"{label}: no fue posible validar la cuadrícula de 0,1 in del schematic.")
        return
    units_per_inch = view_box[2] / width_in
    grid = units_per_inch * 0.1
    elements = svg_elements_by_id(path)
    misaligned: list[str] = []
    for connector_id in connector_ids:
        pin = elements.get(f"{connector_id}pin")
        terminal = elements.get(f"{connector_id}terminal")
        if pin is not None and local_name(pin.tag) == "line":
            for attribute in ("x1", "y1", "x2", "y2"):
                if not is_grid_aligned(float(pin.get(attribute, "0")), grid):
                    misaligned.append(f"{connector_id}pin.{attribute}")
        if terminal is not None and local_name(terminal.tag) == "rect":
            center_x = float(terminal.get("x", "0")) + float(terminal.get("width", "0")) / 2
            center_y = float(terminal.get("y", "0")) + float(terminal.get("height", "0")) / 2
            if not is_grid_aligned(center_x, grid):
                misaligned.append(f"{connector_id}terminal.cx")
            if not is_grid_aligned(center_y, grid):
                misaligned.append(f"{connector_id}terminal.cy")
    if misaligned:
        report.error(f"{label}: conectores fuera de la cuadrícula de 0,1 in: {', '.join(misaligned[:12])}")
    else:
        report.success(f"{label}: schematic alineado a una cuadrícula de 0,1 in.")


def validate_component(entry: dict, report: Report, check_packages: bool) -> tuple[str | None, list[Path]]:
    path = component_dir(entry)
    label = entry.get("id", str(path))
    try:
        meta = component_metadata(entry)
    except Exception as exc:
        report.error(f"{label}: component.json inválido: {exc}")
        return None, []

    if meta.get("id") != entry.get("id"):
        report.error(f"{label}: el ID de component.json no coincide con library.json.")

    try:
        fzp_path = find_fzp(path)
        fzp_root = ET.parse(fzp_path).getroot()
    except Exception as exc:
        report.error(f"{label}: FZP inválido: {exc}")
        return None, []

    module_id = fzp_root.get("moduleId")
    if not module_id:
        report.error(f"{label}: el FZP no tiene moduleId.")
    if (fzp_root.findtext("version") or "").strip() != str(meta.get("version")):
        report.error(f"{label}: la versión del FZP no coincide con component.json.")
    if fzp_root.get("fritzingVersion") != str(meta.get("minimum_fritzing_version")):
        report.warning(f"{label}: fritzingVersion del FZP difiere de minimum_fritzing_version.")

    connectors = list(fzp_root.findall("./connectors/connector"))
    connector_ids = [connector.get("id", "") for connector in connectors]
    expected_ids = [f"connector{index}" for index in range(len(connectors))]
    if connector_ids != expected_ids:
        report.error(f"{label}: los conectores no están numerados correlativamente desde connector0.")
    if len(connector_ids) != len(set(connector_ids)):
        report.error(f"{label}: existen IDs de conectores duplicados.")

    svg_paths: dict[str, Path] = {}
    for view_tag, kind in (("iconView", "icon"), ("breadboardView", "breadboard"), ("schematicView", "schematic")):
        layers = fzp_root.find(f"./views/{view_tag}/layers")
        image_ref = layers.get("image") if layers is not None else None
        if not image_ref:
            report.error(f"{label}: falta la referencia de {view_tag}.")
            continue
        expected_name = expected_svg_archive_name(kind, image_ref)
        svg_path = path / "source" / expected_name
        svg_paths[kind] = svg_path
        if not svg_path.exists():
            report.error(f"{label}: no existe {expected_name}.")
            continue
        try:
            ids = svg_elements_by_id(svg_path)
        except Exception as exc:
            report.error(f"{label}: SVG {kind} inválido: {exc}")
            continue
        if kind in {"breadboard", "schematic"}:
            missing: list[str] = []
            for connector in connectors:
                mapping = connector.find(f"./views/{kind}View/p")
                if mapping is None:
                    missing.append(f"{connector.get('id')}:mapping")
                    continue
                for attribute in ("svgId", "terminalId"):
                    mapped_id = mapping.get(attribute)
                    if mapped_id and mapped_id not in ids:
                        missing.append(mapped_id)
            if missing:
                report.error(f"{label}: referencias faltantes en {kind}: {', '.join(missing[:12])}")

    if "schematic" in svg_paths and svg_paths["schematic"].exists():
        validate_schematic_grid(svg_paths["schematic"], connector_ids, report, label)

    if meta.get("documentation_only") and fzp_root.find("./views/pcbView") is None:
        report.success(f"{label}: pieza de documentación sin vista PCB, según configuración.")
    elif not meta.get("documentation_only") and fzp_root.find("./views/pcbView") is None:
        report.warning(f"{label}: falta pcbView y la pieza no está marcada como documentation_only.")

    pinmap_value = meta.get("pinmap")
    if pinmap_value:
        pinmap_path = path / str(pinmap_value)
        if not pinmap_path.exists():
            report.error(f"{label}: no existe el mapa de pines {pinmap_value}.")
        else:
            with pinmap_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            if len(rows) != len(connectors):
                report.error(f"{label}: el mapa de pines tiene {len(rows)} filas y el FZP {len(connectors)} conectores.")
            for connector, row in zip(connectors, rows):
                if row.get("connector_id") != connector.get("id") or row.get("name") != connector.get("name"):
                    report.error(f"{label}: diferencia entre PinMap y FZP en {connector.get('id')}.")
                    break

    files = source_files(path)
    if check_packages:
        expected_name = package_filename(meta)
        package_locations = [path / "release" / expected_name, ROOT / "releases" / "individual-parts" / expected_name]
        for package in package_locations:
            if not package.exists():
                report.error(f"{label}: falta el paquete {package.relative_to(ROOT)}.")
                continue
            with zipfile.ZipFile(package) as archive:
                archive_names = set(archive.namelist())
                expected_names = {file.name for file in files}
                if archive_names != expected_names:
                    report.error(f"{label}: contenido inesperado en {package.relative_to(ROOT)}.")
                for file in files:
                    if file.name in archive_names and archive.read(file.name) != file.read_bytes():
                        report.error(f"{label}: {file.name} del paquete no coincide con source/.")
        if all(package.exists() for package in package_locations):
            if package_locations[0].read_bytes() != package_locations[1].read_bytes():
                report.error(f"{label}: las dos copias del .fzpz no son idénticas.")

    report.success(f"{label}: {len(connectors)} conectores y XML/SVG verificados.")
    return module_id, files


def validate_bin(config: dict, module_ids: list[str], component_files: list[Path], report: Report) -> None:
    release = ROOT / "releases" / library_release_filename(config)
    source_fzb = ROOT / "library" / "source" / f"{config['slug']}.fzb"
    if not source_fzb.exists():
        report.error("Falta el archivo fuente .fzb de la biblioteca.")
    if not release.exists():
        report.error(f"Falta la biblioteca {release.relative_to(ROOT)}.")
        return
    with zipfile.ZipFile(release) as archive:
        names = set(archive.namelist())
        fzb_name = library_fzb_archive_name(config)
        if fzb_name not in names:
            report.error(f"El .fzbz no contiene {fzb_name}.")
            return
        bin_root = ET.fromstring(archive.read(fzb_name))
        refs = [instance.get("moduleIdRef") for instance in bin_root.findall("./instances/instance")]
        if refs != module_ids:
            report.error("Las piezas referenciadas por el .fzb no coinciden con library.json.")
        icon_name = Path(str(config["icon"])).name
        if icon_name not in names:
            report.error("El ícono del almacén no está dentro del .fzbz.")
        for file in component_files:
            if file.name not in names or archive.read(file.name) != file.read_bytes():
                report.error(f"El .fzbz no contiene la versión actual de {file.name}.")
    report.success(f"Biblioteca completa verificada: {release.name}.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida las fuentes y paquetes de la biblioteca Fritzing.")
    parser.add_argument("--component", help="Valida solo un componente por ID.")
    parser.add_argument("--source-only", action="store_true", help="No exige que existan los paquetes generados.")
    args = parser.parse_args()

    report = Report()
    config = library_config()
    entries = component_entries(enabled_only=False)
    if args.component:
        entries = [entry for entry in entries if entry.get("id") == args.component]
        if not entries:
            print(f"ERROR: componente desconocido: {args.component}")
            return 2

    module_ids: list[str] = []
    all_files: list[Path] = []
    for entry in entries:
        module_id, files = validate_component(entry, report, check_packages=not args.source_only)
        if entry.get("enabled") and module_id:
            module_ids.append(module_id)
            all_files.extend(files)

    if not args.component and not args.source_only:
        validate_bin(config, module_ids, all_files, report)
        sums = ROOT / "releases" / "SHA256SUMS.txt"
        if sums.exists():
            report.success(f"Archivo de verificaciones disponible: {sums.relative_to(ROOT)}.")
        else:
            report.warning("No existe releases/SHA256SUMS.txt.")

    for message in report.ok:
        print(f"OK: {message}")
    for message in report.warnings:
        print(f"ADVERTENCIA: {message}")
    for message in report.errors:
        print(f"ERROR: {message}")

    print(f"\nResultado: {len(report.errors)} error(es), {len(report.warnings)} advertencia(s).")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
