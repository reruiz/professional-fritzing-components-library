from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(script: str, *arguments: str) -> None:
    command = [sys.executable, str(ROOT / "scripts" / script), *arguments]
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    print("\n[1/4] Construyendo piezas individuales...", flush=True)
    run("build_component.py")
    print("\n[2/4] Actualizando catálogo...", flush=True)
    run("build_catalog.py")
    print("\n[3/4] Construyendo biblioteca completa...", flush=True)
    run("build_library.py")
    print("\n[4/4] Validando resultados...", flush=True)
    run("validate_library.py")
    print("\nConstrucción finalizada correctamente.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
