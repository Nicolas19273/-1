"""
Join In para computador.

Para abrirlo desde el código:   python main.py
(En Windows conviene antes:     pip install tzdata   para la hora de Chile.)

El .exe de Windows lo arma GitHub Actions con PyInstaller a partir de este archivo.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from joinin.app import iniciar  # noqa: E402

if __name__ == "__main__":
    iniciar()
