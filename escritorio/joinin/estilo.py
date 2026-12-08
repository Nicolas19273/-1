"""
Colores y letras del programa.

La idea: una página sencilla, como la de un centro de estudiantes bien hecha.
Fondo blanco, texto oscuro, verde para lo que se puede tocar y el amarillo
del «+1» para marcar lo que falta. Los títulos van en Literata (una letra con
serifas, de lectura, incluida en assets/letras); el resto, en la letra del
sistema (Segoe UI en Windows), como cualquier página.
"""

from __future__ import annotations

import ctypes
import os
import sys
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import ttk
from types import SimpleNamespace

CARPETA_ASSETS = Path(__file__).with_name("assets")
CARPETA_LETRAS = CARPETA_ASSETS / "letras"

PAPEL = "#FFFFFF"  # fondo
SUAVE = "#F4F6F2"  # cajas de datos, filas al pasar el mouse
LINEA = "#DFE3DC"  # bordes y separadores
TINTA = "#1E2420"  # texto
GRIS = "#5B645E"  # texto secundario
VERDE = "#17603E"  # botones y enlaces
VERDE_OSCURO = "#0F4A2F"
VERDE_SUAVE = "#E3EFE6"
AMARILLO = "#FFD21F"  # el «+1»
RESALTE = "#FFE680"  # como un destacador: «Faltan 2»
ROJO = "#A8321F"
ROJO_SUAVE = "#FBE8E4"
BLANCO = "#FFFFFF"

ANCHO_COLUMNA = 760  # ancho máximo del contenido, como una página

LETRAS: SimpleNamespace | None = None  # las letras con nombre (las arma preparar)
ESCALA = 1.0  # 1.25 o 1.5 en pantallas con zoom de Windows (la calcula preparar)


def px(medida: float) -> int:
    """Una medida en píxeles «de 100 %», ajustada al zoom de la pantalla."""
    return round(medida * ESCALA)

# Cada categoría tiene un color (para el cuadradito junto a su nombre).
COLORES = {
    "futbol": "#1F7A4C",
    "basquetbol": "#C2520A",
    "tenis_padel": "#6B7A12",
    "voleibol": "#0B6E80",
    "juegos_mesa": "#5B33B8",
    "videojuegos": "#3B45B5",
    "estudio": "#1D4FA8",
    "salida": "#B3225F",
    "otro": "#56645C",
}


def color_de(categoria: str) -> str:
    return COLORES.get(categoria, COLORES["otro"])


def registrar_letras() -> None:
    """
    Pone Literata a disposición del programa sin instalarla en el computador.
    Hay que llamarlo antes de crear la ventana. Si no se puede, se usa Georgia.
    """
    archivos = sorted(CARPETA_LETRAS.glob("*.ttf"))
    try:
        if sys.platform.startswith("win"):
            privada = 0x10  # FR_PRIVATE: solo para este programa
            for archivo in archivos:
                ctypes.windll.gdi32.AddFontResourceExW(str(archivo), privada, 0)
        elif sys.platform.startswith("linux"):
            fc = ctypes.CDLL("libfontconfig.so.1")
            fc.FcConfigAppFontAddDir(None, str(CARPETA_LETRAS).encode())
    except Exception:  # sin la letra, los títulos salen en otra con serifas
        pass


def activar_nitidez() -> None:
    """En Windows con pantallas grandes, que el texto se vea nítido y no borroso."""
    if sys.platform.startswith("win"):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def _primera(familias: set[str], opciones: list[str]) -> str:
    return next((o for o in opciones if o in familias), "TkDefaultFont")


def preparar(raiz: tk.Tk) -> SimpleNamespace:
    """Crea las letras con nombre que usa todo el programa y calcula el zoom de la pantalla."""
    global ESCALA
    ESCALA = max(1.0, min(raiz.winfo_fpixels("1i") / 96, 3.0))
    familias = set(tkfont.families(raiz))
    serif = _primera(familias, ["Literata", "Georgia", "Cambria", "DejaVu Serif", "Times New Roman"])
    sans = _primera(familias, ["Segoe UI", "Helvetica Neue", "Inter", "Ubuntu", "DejaVu Sans", "Arial"])
    if os.environ.get("JOININ_LETRA"):  # para probar con otra letra
        sans = os.environ["JOININ_LETRA"]

    def letra(familia: str, tam: int, negrita: bool = False, subrayado: bool = False) -> tkfont.Font:
        return tkfont.Font(raiz, family=familia, size=tam, weight="bold" if negrita else "normal",
                           underline=subrayado)

    L = SimpleNamespace(
        serif=serif,
        sans=sans,
        portada=letra(serif, 34, True),
        h1=letra(serif, 24, True),
        h2=letra(serif, 16, True),
        h3=letra(serif, 13, True),
        cifra=letra(serif, 26, True),
        texto=letra(sans, 11),
        texto_negrita=letra(sans, 11, True),
        chico=letra(sans, 9),
        chico_negrita=letra(sans, 9, True),
        enlace=letra(sans, 11, subrayado=True),
        enlace_chico=letra(sans, 9, subrayado=True),
        boton=letra(sans, 10, True),
        marca=letra(serif, 17, True),
        ficha=letra(serif, 12, True),
    )
    raiz.option_add("*Font", L.texto)
    raiz.option_add("*TCombobox*Listbox.font", L.texto)
    raiz.option_add("*TCombobox*Listbox.background", BLANCO)
    raiz.option_add("*TCombobox*Listbox.selectBackground", VERDE_SUAVE)
    raiz.option_add("*TCombobox*Listbox.selectForeground", TINTA)

    # ttk (listas desplegables y barras de desplazamiento) con el mismo aspecto en todos los sistemas.
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure("TCombobox", padding=(9, 7), foreground=TINTA, fieldbackground=BLANCO, background=BLANCO,
                     bordercolor="#C5CCC2", lightcolor=BLANCO, darkcolor=BLANCO, arrowcolor=GRIS, arrowsize=14)
    estilo.map("TCombobox", fieldbackground=[("readonly", BLANCO)], bordercolor=[("focus", VERDE)],
               lightcolor=[("focus", VERDE)], selectbackground=[("readonly", BLANCO)],
               selectforeground=[("readonly", TINTA)])
    estilo.configure("Vertical.TScrollbar", background="#D3D8D0", troughcolor=PAPEL, bordercolor=PAPEL,
                     lightcolor="#D3D8D0", darkcolor="#D3D8D0", arrowcolor=GRIS, gripcount=0, arrowsize=12)
    estilo.map("Vertical.TScrollbar", background=[("active", "#B9C0B5")])
    global LETRAS
    LETRAS = L
    return L
