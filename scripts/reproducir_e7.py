"""Ejecuta los tres notebooks de la entrega y contrasta las salidas con E7."""

import argparse
import os
import platform
import sys
from importlib.metadata import version
from pathlib import Path

from jupyter_client import KernelManager
from nbclient import NotebookClient
import nbformat

from verificar_e7 import (
    NOTEBOOKS, ROOT, SPEC, leer_json, verificar_ejecucion,
    verificar_huellas, verificar_referencia,
)


def ejecutar(destino):
    base = (ROOT / ".cache/reproduccion").resolve()
    destino = (ROOT / destino).resolve()
    if destino == base or not destino.is_relative_to(base):
        raise ValueError("Elegí un subdirectorio nuevo de .cache/reproduccion/.")
    entorno = {"python": platform.python_version()}
    entorno.update({
        paquete: version(paquete) for paquete in leer_json(SPEC)["entorno"] if paquete != "python"
    })
    if entorno != leer_json(SPEC)["entorno"]:
        raise ValueError(f"Entorno distinto del fijado para E7: {entorno}")

    verificar_huellas()
    verificar_referencia()
    destino.mkdir(parents=True, exist_ok=False)
    ejecutados = destino / "notebooks"
    ejecutados.mkdir()
    env = {
        **os.environ,
        "ML1_RUN_DIR": str(destino),
        "MPLBACKEND": "module://matplotlib_inline.backend_inline",
        "IPYTHONDIR": str(destino / "ipython"),
        "JUPYTER_RUNTIME_DIR": str(destino),
        "MPLCONFIGDIR": str(destino / "matplotlib"),
        "JOBLIB_TEMP_FOLDER": str(destino / "joblib"),
    }
    for nombre in NOTEBOOKS:
        print(f"Ejecutando {nombre}", flush=True)
        nb = nbformat.read(ROOT / "notebooks" / nombre, as_version=4)
        kernel = KernelManager(kernel_name="python3", connection_file=str(destino / "kernel.json"))
        kernel.kernel_spec.argv[0] = sys.executable
        client = NotebookClient(nb, km=kernel, timeout=1800)
        log = ejecutados / Path(nombre).with_suffix(".stderr.log")
        with log.open("wb") as stderr:
            client.execute(cwd=str(ROOT), env=env, cleanup_kc=True, stderr=stderr)
        nbformat.write(nb, ejecutados / nombre)

    verificar_ejecucion(destino)
    verificar_huellas()
    print(f"E0 y E7 coinciden con sus referencias. Salidas: {destino}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    try:
        ejecutar(args.output_dir)
    except (FileExistsError, ValueError) as error:
        parser.exit(1, f"{error}\n")
