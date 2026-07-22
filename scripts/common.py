from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Iterable, Mapping
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "library" / "library.json"
ZIP_TIMESTAMP = (2026, 1, 1, 0, 0, 0)


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def library_config() -> dict:
    return load_json(CONFIG_PATH)


def component_entries(enabled_only: bool = False) -> list[dict]:
    entries = library_config().get("components", [])
    if enabled_only:
        entries = [entry for entry in entries if entry.get("enabled", False)]
    return entries


def component_dir(entry: Mapping[str, object]) -> Path:
    return ROOT / str(entry["path"])


def component_metadata(entry: Mapping[str, object]) -> dict:
    path = component_dir(entry) / "component.json"
    data = load_json(path)
    data["_dir"] = path.parent
    return data


def source_files(component_path: Path) -> list[Path]:
    source = component_path / "source"
    return sorted(path for path in source.iterdir() if path.is_file() and path.suffix.lower() in {".fzp", ".svg"})


def find_fzp(component_path: Path) -> Path:
    matches = sorted((component_path / "source").glob("part.*.fzp"))
    if len(matches) != 1:
        raise ValueError(f"Se esperaba exactamente un archivo part.*.fzp en {component_path / 'source'}, encontrados: {len(matches)}")
    return matches[0]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_deterministic_zip(output: Path, files: Mapping[str, Path]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    if temporary.exists():
        temporary.unlink()
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for archive_name in sorted(files):
            source = files[archive_name]
            info = zipfile.ZipInfo(archive_name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes())
    temporary.replace(output)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def svg_elements_by_id(path: Path) -> dict[str, ET.Element]:
    root = ET.parse(path).getroot()
    result: dict[str, ET.Element] = {}
    for element in root.iter():
        element_id = element.get("id")
        if element_id:
            if element_id in result:
                raise ValueError(f"ID SVG duplicado {element_id} en {path}")
            result[element_id] = element
    return result


def parse_inches(value: str | None) -> float | None:
    if not value:
        return None
    match = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)in\s*", value)
    return float(match.group(1)) if match else None


def package_filename(meta: Mapping[str, object]) -> str:
    return str(meta["release_filename"])


def library_release_filename(config: Mapping[str, object]) -> str:
    return f"{config['slug']}_Fritzing_v{config['version']}.fzbz"


def library_fzb_archive_name(config: Mapping[str, object]) -> str:
    return f"bin.{config['slug']}_v{config['version']}.fzb"


def make_bin_xml(config: Mapping[str, object], module_ids: Iterable[str]) -> ET.ElementTree:
    module = ET.Element(
        "module",
        {
            "fritzingVersion": str(config["fritzing_version"]),
            "icon": Path(str(config["icon"])).name,
        },
    )
    ET.SubElement(module, "title").text = str(config["name"])
    instances = ET.SubElement(module, "instances")
    for module_id in module_ids:
        instance = ET.SubElement(instances, "instance", {"moduleIdRef": module_id, "path": ""})
        views = ET.SubElement(instance, "views")
        icon_view = ET.SubElement(views, "iconView", {"layer": "icon"})
        ET.SubElement(icon_view, "geometry", {"z": "-1", "x": "-1", "y": "-1"})
    ET.indent(module, space="  ")
    return ET.ElementTree(module)


def write_xml(tree: ET.ElementTree, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="UTF-8", xml_declaration=True)
