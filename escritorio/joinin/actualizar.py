"""
Actualizar el programa sin ir a GitHub.

Al abrir, el programa pregunta a GitHub cuál es la versión más nueva. Si hay
una y el programa es el JoinIn.exe de Windows, el botón «Actualizar» baja el
.exe nuevo, cierra este y deja un pequeño ayudante (.bat) que reemplaza el
archivo y lo vuelve a abrir. La sesión no se pierde: vive en la carpeta de
datos del usuario, no en el .exe.

Si el programa se abrió con Python (desde el código), no hay nada que
reemplazar: se abre la página de la versión nueva para bajarla.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Callable

from .cliente import _contexto_ssl


def es_exe() -> bool:
    """¿Corre como el JoinIn.exe armado con PyInstaller (y no con Python)?"""
    return bool(getattr(sys, "frozen", False)) and sys.platform.startswith("win")


def descargar(url: str, al_avanzar: Callable[[float], None] | None = None) -> Path:
    """Baja el .exe nuevo a una carpeta temporal y devuelve dónde quedó."""
    destino = Path(tempfile.mkdtemp(prefix="joinin-")) / "JoinIn-nuevo.exe"
    pedido = urllib.request.Request(url, headers={"User-Agent": "JoinIn-Escritorio"})
    with urllib.request.urlopen(pedido, timeout=60, context=_contexto_ssl()) as respuesta, open(destino, "wb") as archivo:
        total = int(respuesta.headers.get("Content-Length") or 0)
        bajado = 0
        while True:
            trozo = respuesta.read(256 * 1024)
            if not trozo:
                break
            archivo.write(trozo)
            bajado += len(trozo)
            if al_avanzar is not None and total:
                al_avanzar(bajado / total)
    if destino.stat().st_size < 1_000_000:
        raise OSError("La descarga quedó incompleta.")
    return destino


def reemplazar_y_reiniciar(nuevo: Path) -> None:
    """
    Deja corriendo un .bat que espera a que este programa se cierre, pone el
    .exe nuevo en el lugar del actual y lo abre. Después hay que cerrar el programa.
    """
    actual = Path(sys.executable)
    ayudante = nuevo.with_name("actualizar-joinin.bat")
    ayudante.write_text(
        "@echo off\r\n"
        ":esperar\r\n"
        "timeout /t 1 /nobreak >nul\r\n"
        f'tasklist /fi "PID eq {os.getpid()}" | find "{os.getpid()}" >nul && goto esperar\r\n'
        f'move /y "{nuevo}" "{actual}" >nul\r\n'
        f'start "" "{actual}"\r\n'
        'del "%~f0"\r\n',
        encoding="mbcs" if sys.platform.startswith("win") else "utf-8",
    )
    sin_ventana = 0x08000000  # CREATE_NO_WINDOW
    separado = 0x00000008  # DETACHED_PROCESS
    subprocess.Popen(["cmd", "/c", str(ayudante)], creationflags=sin_ventana | separado, close_fds=True)
