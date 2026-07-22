from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from common import (
    ROOT,
    component_dir,
    component_entries,
    find_fzp,
    library_config,
    library_fzb_archive_name,
    library_release_filename,
    make_bin_xml,
    sha256_file,
    source_files,
    write_deterministic_zip,
    write_xml,
)


def main() -> int:
    config = library_config()
    entries = component_entries(enabled_only=True)
    module_ids: list[str] = []
    package_files: dict[str, Path] = {}

    for entry in entries:
        path = component_dir(entry)
        fzp = find_fzp(path)
        module_id = ET.parse(fzp).getroot().get("moduleId")
        if not module_id:
            raise ValueError(f"El componente {entry['id']} no tiene moduleId.")
        module_ids.append(module_id)
        for file in source_files(path):
            if file.name in package_files:
                raise ValueError(f"Nombre duplicado dentro de la biblioteca: {file.name}")
            package_files[file.name] = file

    source_fzb = ROOT / "library" / "source" / f"{config['slug']}.fzb"
    tree = make_bin_xml(config, module_ids)
    write_xml(tree, source_fzb)

    archive_fzb_name = library_fzb_archive_name(config)
    package_files[archive_fzb_name] = source_fzb
    icon_path = ROOT / str(config["icon"])
    package_files[icon_path.name] = icon_path

    release = ROOT / "releases" / library_release_filename(config)
    write_deterministic_zip(release, package_files)

    checksum_targets = sorted((ROOT / "releases" / "individual-parts").glob("*.fzpz")) + [release]
    checksum_text = "".join(f"{sha256_file(path)}  {path.relative_to(ROOT / 'releases').as_posix()}\n" for path in checksum_targets)
    (ROOT / "releases" / "SHA256SUMS.txt").write_text(checksum_text, encoding="utf-8")

    print(f"Fuente .fzb: {source_fzb.relative_to(ROOT)}")
    print(f"Biblioteca:  {release.relative_to(ROOT)}")
    print("Hashes:      releases/SHA256SUMS.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
