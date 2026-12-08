"""
Levanta el servidor de Join In de la raíz en este computador, para probar el
programa sin tocar el de verdad: base SQLite nueva en una carpeta temporal,
sin enviar correos (el código viene en la respuesta) y con un buscador de
lugares falso.

    python escritorio/pruebas/servidor_prueba.py PUERTO CLAVE_ADMIN

Imprime «LISTO <puerto>» cuando ya responde.
"""

from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
os.environ.pop("BREVO_API_KEY", None)
os.environ.pop("DATABASE_URL", None)

import datos  # noqa: E402

datos.URL_BD = ""
datos.RUTA_BD = Path(tempfile.mkdtemp(prefix="joinin-prueba-")) / "avisos.db"

import uvicorn  # noqa: E402

import acceso  # noqa: E402
import app as servidor_app  # noqa: E402
import lugares  # noqa: E402

PUERTO = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
CLAVE = sys.argv[2] if len(sys.argv) > 2 else "clave-de-prueba"

datos.administracion.usar_clave(CLAVE)
acceso.acceso.SEGUNDOS_ENTRE_ENVIOS = 0
lugares.buscador.buscar = lambda q: (
    [
        lugares.Lugar("Cancha sintética Campus Chuyaca", "Av. Fuchslocher 1305, Osorno", -40.5874, -73.0882,
                      tipo="Cancha"),
        lugares.Lugar("Gimnasio ULagos", "Campus Chuyaca, Osorno", -40.5869, -73.0876, tipo="Gimnasio"),
    ]
    if q.strip()
    else []
)

servidor = uvicorn.Server(uvicorn.Config(servidor_app.servidor, host="127.0.0.1", port=PUERTO, log_level="warning"))
hilo = threading.Thread(target=servidor.run, daemon=True)
hilo.start()
for _ in range(400):
    if servidor.started:
        break
    time.sleep(0.05)
print(f"LISTO {PUERTO}", flush=True)
try:
    while hilo.is_alive():
        time.sleep(0.5)
except KeyboardInterrupt:
    pass
