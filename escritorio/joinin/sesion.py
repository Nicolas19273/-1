"""
Dónde guarda el programa su identificación en este computador.

La primera vez se crea un token al azar (32 letras y números) que identifica
al computador ante el servidor, como antes lo hacía el celular. Queda en un
archivo dentro de la carpeta de datos del usuario:

  Windows: %APPDATA%\\JoinIn\\sesion.json
  Mac:     ~/Library/Application Support/JoinIn/sesion.json
  Linux:   ~/.config/joinin/sesion.json

Si se borra ese archivo, el programa queda como recién instalado (y el
correo, unido al token anterior, hay que liberarlo desde la administración).
"""

from __future__ import annotations

import json
import os
import secrets
import sys
from pathlib import Path


def carpeta_datos() -> Path:
    if os.environ.get("JOININ_DATOS"):  # para las pruebas
        return Path(os.environ["JOININ_DATOS"])
    if sys.platform.startswith("win"):
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "JoinIn"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "JoinIn"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "joinin"


class Sesion:
    ARCHIVO = "sesion.json"

    def __init__(self, carpeta: Path | None = None):
        self.carpeta = Path(carpeta) if carpeta else carpeta_datos()
        self.datos: dict = {}
        try:
            self.datos = json.loads((self.carpeta / self.ARCHIVO).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.datos = {}

    @property
    def token(self) -> str:
        token = str(self.datos.get("token") or "")
        if len(token) != 32:
            token = secrets.token_hex(16)
            self.datos["token"] = token
            self.guardar()
        return token

    def guardar(self) -> None:
        try:
            self.carpeta.mkdir(parents=True, exist_ok=True)
            (self.carpeta / self.ARCHIVO).write_text(json.dumps(self.datos), encoding="utf-8")
        except OSError:
            pass  # sin poder guardar, el programa funciona igual mientras esté abierto
