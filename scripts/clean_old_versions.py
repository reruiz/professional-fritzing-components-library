from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDIVIDUAL_PARTS_DIR = ROOT / "releases" / "individual-parts"

PACKAGE_PATTERN = re.compile(
    r"^(?P<base>.+)_v(?P<version>\d+\.\d+\.\d+)\.fzpz$",
    re.IGNORECASE,
)


def parse_version(version: str) -> tuple[int, int, int]:
    """Convierte 1.2.3 en una tupla comparable: (1, 2, 3)."""
    return tuple(int(part) for part in version.split("."))


def clean_old_versions(directory: Path) -> int:
    if not directory.exists():
        print(f"ADVERTENCIA: no existe la carpeta {directory}")
        return 0

    packages: dict[str, list[tuple[tuple[int, int, int], Path]]] = defaultdict(list)

    for package_path in directory.glob("*.fzpz"):
        match = PACKAGE_PATTERN.match(package_path.name)

        if not match:
            print(f"OMITIDO: nombre sin versión reconocible: {package_path.name}")
            continue

        base_name = match.group("base")
        version = parse_version(match.group("version"))

        packages[base_name].append((version, package_path))

    deleted_count = 0

    for base_name, versions in packages.items():
        versions.sort(key=lambda item: item[0], reverse=True)

        current_version, current_path = versions[0]

        print(
            f"CONSERVADO: {current_path.name} "
            f"(versión {'.'.join(map(str, current_version))})"
        )

        for old_version, old_path in versions[1:]:
            old_path.unlink()
            deleted_count += 1

            print(
                f"ELIMINADO: {old_path.name} "
                f"(versión {'.'.join(map(str, old_version))})"
            )

    return deleted_count


def main() -> int:
    deleted_count = clean_old_versions(INDIVIDUAL_PARTS_DIR)

    print()
    print(f"Resultado: {deleted_count} versión(es) antigua(s) eliminada(s).")

    return 0


if __name__ == "__main__":
    sys.exit(main())