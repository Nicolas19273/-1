"""
Arma las letras de los títulos del programa a partir de Literata
(The Literata Project Authors, licencia SIL OFL 1.1):

  Literata-Regular.ttf   peso 400
  Literata-Bold.ttf      peso 620 (un negrito suave), marcado como «Bold»

Literata viene como fuente «variable»; Tkinter solo distingue normal y negrita,
así que se fijan dos pesos y se recortan a los caracteres del español para que
el programa pese poco. Los .ttf ya están en joinin/assets/letras.

Uso (una sola vez):
  python herramientas/armar_letras.py "Literata[opsz,wght].ttf" joinin/assets/letras
Origen: https://github.com/google/fonts/tree/main/ofl/literata
"""

import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

CARACTERES = "U+0020-007E,U+00A0-00FF,U+0100-017F,U+2010-2027,U+2030-203A,U+20AC,U+2122,U+2190-2193,U+2212"
VARIANTES = {
    "Literata-Regular.ttf": ({"opsz": 18, "wght": 400}, "Regular", 400),
    "Literata-Bold.ttf": ({"opsz": 24, "wght": 620}, "Bold", 700),
}


def armar(origen: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for archivo, (ejes, estilo, peso) in VARIANTES.items():
        fuente = instancer.instantiateVariableFont(TTFont(origen), ejes)
        opciones = subset.Options()
        opciones.layout_features = ["kern", "liga", "calt", "locl", "mark", "mkmk"]
        opciones.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
        opciones.notdef_outline = True
        recorte = subset.Subsetter(opciones)
        recorte.populate(unicodes=subset.parse_unicodes(CARACTERES))
        recorte.subset(fuente)
        nombres = fuente["name"]
        for id_ in (16, 17, 21, 22, 25):
            nombres.removeNames(nameID=id_)
        nombres.setName("Literata", 1, 3, 1, 0x409)
        nombres.setName(estilo, 2, 3, 1, 0x409)
        nombres.setName(f"Literata {estilo}", 4, 3, 1, 0x409)
        nombres.setName(f"Literata-{estilo}", 6, 3, 1, 0x409)
        fuente["OS/2"].usWeightClass = peso
        fuente["OS/2"].fsSelection = 0x20 if estilo == "Bold" else 0x40
        fuente["head"].macStyle = 1 if estilo == "Bold" else 0
        if "STAT" in fuente:
            del fuente["STAT"]
        fuente.save(destino / archivo)
        print(f"{archivo}: {(destino / archivo).stat().st_size // 1024} KB")


if __name__ == "__main__":
    armar(Path(sys.argv[1]), Path(sys.argv[2]))
