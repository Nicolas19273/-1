"""
Escribe las fotos de una carpeta en el registro de GitHub Actions (como texto
base64), para poder revisarlas sin bajar archivos.

    python escritorio/pruebas/fotos_al_registro.py CARPETA
"""

import base64
import io
import sys
from pathlib import Path

from PIL import Image

for ruta in sorted(Path(sys.argv[1]).glob("*.png")):
    imagen = Image.open(ruta).convert("RGB")
    imagen.thumbnail((1100, 1100))
    salida = io.BytesIO()
    imagen.save(salida, "JPEG", quality=72)
    print(f"--- foto {ruta.stem} ---")
    print(base64.b64encode(salida.getvalue()).decode())
    print("--- fin ---")
