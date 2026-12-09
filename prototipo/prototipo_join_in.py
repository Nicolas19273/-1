from __future__ import annotations

import ctypes
import random
import re
import sys
import unicodedata
import webbrowser
import tkinter as tk
import tkinter.font as tkfont
from datetime import date, datetime, time, timedelta
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk
from urllib.parse import quote_plus


PAPEL = "#FFFFFF"
SUAVE = "#F4F6F2"
LINEA = "#DFE3DC"
TINTA = "#1E2420"
GRIS = "#5B645E"
VERDE = "#17603E"
VERDE_OSCURO = "#0F4A2F"
VERDE_SUAVE = "#E3EFE6"
AMARILLO = "#FFD21F"
RESALTE = "#FFE680"
ROJO = "#A8321F"
ROJO_SUAVE = "#FBE8E4"
BLANCO = "#FFFFFF"
AYUDA = "#8A938C"
BORDE = "#C5CCC2"

DOMINIO = "alumnos.ulagos.cl"
CORREO_VALIDO = re.compile(r"^[a-z0-9](?:[a-z0-9._-]{0,62}[a-z0-9])?@" + re.escape(DOMINIO) + r"$")
NOMBRE_VALIDO = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]{2,40}$")
CLAVE_ADMIN = "ulagos2026"
INTENTOS_CODIGO = 5
INTENTOS_CLAVE = 5
MAX_PERSONAS = 40
MAX_VALOR = 80000
MAX_COMENTARIO = 200
MAX_DENUNCIAS = 3

COLORES = {"Fútbol": "#1F7A4C", "Básquetbol": "#C2520A", "Tenis / Pádel": "#6B7A12", "Vóleibol": "#0B6E80",
           "Juegos de mesa": "#5B33B8", "Videojuegos": "#3B45B5", "Estudio": "#1D4FA8",
           "Salida / Panorama": "#B3225F", "Otro": "#56645C"}
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MOTIVOS = ["Contenido ofensivo o inapropiado", "Spam o publicidad", "Información falsa o engañosa",
           "Puede ser peligroso", "Otro motivo"]
LUGARES = [
    ("Cancha sintética Campus Chuyaca", "Av. Fuchslocher 1305, Osorno"),
    ("Gimnasio universitario ULagos", "Campus Chuyaca, Osorno"),
    ("Biblioteca Campus Chuyaca", "Av. Fuchslocher 1305, Osorno"),
    ("Sala de estudiantes, edificio B", "Campus Chuyaca, Osorno"),
    ("Parque Chuyaca", "Av. Zenteno, Osorno"),
    ("Plaza de Armas de Osorno", "Centro, Osorno"),
    ("Terminal de buses Osorno", "Errázuriz 1400, Osorno"),
    ("Estadio Rubén Marcos Peralta", "Av. Mackenna, Osorno"),
    ("Playa Maicolpué", "San Juan de la Costa"),
]
PALABRAS_BASE = ["conchetumare", "ctm", "culiao", "culiado", "puta", "mierda", "maraco", "hueon culiao",
                 "pendejo", "imbecil"]

L = None


def sin_tildes(texto: str) -> str:
    texto = texto.lower().replace("ñ", "\0")
    texto = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return texto.replace("\0", "ñ")


def palabras_de(texto: str) -> list[str]:
    return re.findall(r"[a-zñ0-9]+", sin_tildes(texto))


def lista_de_comas(texto: str) -> list[str]:
    return [" ".join(palabras_de(p)) for p in texto.split(",") if palabras_de(p)]


def inicio_de(aviso: dict) -> datetime:
    return datetime.combine(aviso["dia"], aviso["hora"])


def cierre_de(aviso: dict) -> datetime:
    return min(aviso["creado"] + timedelta(hours=aviso["duracion"]), inicio_de(aviso))


def ocupados(aviso: dict) -> int:
    return aviso["van"] + len(aviso["inscritos"])


def libres(aviso: dict) -> int:
    return max(aviso["total"] - ocupados(aviso), 0)


def abierto(aviso: dict) -> bool:
    return not aviso["cancelado"] and libres(aviso) > 0 and cierre_de(aviso) > datetime.now()


def texto_faltan(n: int) -> str:
    if n <= 0:
        return "Grupo completo"
    return "Falta 1 persona" if n == 1 else f"Faltan {n} personas"


def texto_corto_faltan(n: int) -> str:
    return "Completo" if n <= 0 else "Falta 1" if n == 1 else f"Faltan {n}"


def texto_dia(dia: date) -> str:
    hoy = date.today()
    if dia == hoy:
        return "Hoy"
    if dia == hoy + timedelta(days=1):
        return "Mañana"
    return f"{DIAS[dia.weekday()]} {dia.day}"


def texto_dia_largo(dia: date) -> str:
    texto = f"{DIAS[dia.weekday()]} {dia.day} {MESES[dia.month - 1]}"
    if dia == date.today():
        return f"Hoy, {texto}"
    if dia == date.today() + timedelta(days=1):
        return f"Mañana, {texto}"
    return texto.capitalize()


def texto_cuando(aviso: dict) -> str:
    dia = aviso["dia"]
    hora = aviso["hora"].strftime("%H:%M")
    hoy = date.today()
    if dia == hoy:
        return f"Hoy a las {hora}"
    if dia == hoy + timedelta(days=1):
        return f"Mañana a las {hora}"
    return f"El {DIAS[dia.weekday()]} {dia.day} {MESES[dia.month - 1]} a las {hora}"


def texto_valor(valor: int) -> str:
    return "Gratis" if not valor else "$" + f"{valor:,}".replace(",", ".") + " por persona"


def texto_falta_tiempo(hasta: datetime) -> str:
    minutos = int((hasta - datetime.now()).total_seconds() // 60)
    if minutos <= 0:
        return "Cerrado"
    if minutos < 60:
        return f"Cierra en {minutos} min"
    horas, minutos = divmod(minutos, 60)
    if horas < 24:
        return f"Cierra en {horas} h {minutos} min"
    return f"Cierra en {horas // 24} d {horas % 24} h"


def texto_hace(momento: datetime) -> str:
    minutos = int((datetime.now() - momento).total_seconds() // 60)
    if minutos < 1:
        return "recién"
    if minutos < 60:
        return f"hace {minutos} min"
    if minutos < 60 * 24:
        return f"hace {minutos // 60} h"
    return f"hace {minutos // (60 * 24)} d"


def leer_valor(texto: str) -> int | None:
    limpio = texto.replace("$", "").replace(".", "").replace(" ", "")
    return int(limpio) if limpio.isdigit() else None


def nuevo_codigo() -> str:
    return f"{random.randint(0, 999999):06d}"


class Datos:

    def __init__(self):
        self.siguiente = 1
        self.usuario: dict | None = None
        self.es_admin = False
        self.correo_pendiente = ""
        self.codigo = ""
        self.intentos = 0
        self.intentos_clave = 0
        self.reglas: list[dict] = []
        self.bloqueados: list[dict] = []
        self.avisos: list[dict] = []
        ahora = datetime.now()
        hoy = date.today()
        self.correos = [
            {"nombre": "Nicolás Pérez", "correo": f"nicolas.perez@{DOMINIO}", "usado": ahora - timedelta(hours=1)},
            {"nombre": "Camila Rojas", "correo": f"camila.rojas@{DOMINIO}", "usado": ahora - timedelta(hours=2)},
            {"nombre": "Matías Soto", "correo": f"matias.soto@{DOMINIO}", "usado": ahora - timedelta(hours=5)},
            {"nombre": "Fernanda Vera", "correo": f"fernanda.vera@{DOMINIO}", "usado": ahora - timedelta(days=1)},
            {"nombre": "Diego Muñoz", "correo": f"diego.munoz@{DOMINIO}", "usado": ahora - timedelta(days=1)},
            {"nombre": "Javiera Castro", "correo": f"javiera.castro@{DOMINIO}", "usado": ahora - timedelta(days=2)},
        ]
        gente = {c["nombre"].split()[0]: c for c in self.correos}
        tarde = ahora.hour >= 19

        pichanga = self.nuevo_aviso("Pichanga 7 vs 7, nos falta uno", "Fútbol", "Cancha sintética Campus Chuyaca",
                                    hoy + timedelta(days=1 if tarde else 0), time(20, 30), 5, 7, 1500,
                                    "Se paga la cancha entre todos. Traer polera oscura y canilleras.",
                                    gente["Camila"], creado=ahora - timedelta(hours=2))
        catan = self.nuevo_aviso("Catan y Dixit en la sala de estudiantes", "Juegos de mesa",
                                 "Sala de estudiantes, edificio B", hoy + timedelta(days=1), time(18, 0), 3, 6, 0, "",
                                 gente["Fernanda"], duracion=48, creado=ahora - timedelta(hours=3))
        calculo = self.nuevo_aviso("Junta de estudio: Cálculo II", "Estudio", "Biblioteca Campus Chuyaca, sala 3",
                                   hoy + timedelta(days=1), time(16, 0), 2, 5, 0,
                                   "Repasamos integrales para el certamen del viernes.", gente["Matías"],
                                   creado=ahora - timedelta(hours=5))
        self.nuevo_aviso("3 vs 3 en el gimnasio", "Básquetbol", "Gimnasio universitario ULagos",
                         hoy + timedelta(days=1), time(19, 0), 4, 6, 0, "", gente["Diego"],
                         creado=ahora - timedelta(hours=6))
        self.nuevo_aviso("Salida al Volcán Osorno", "Salida / Panorama", "Terminal de buses Osorno",
                         hoy + timedelta(days=3), time(8, 0), 3, 8, 5000,
                         "Vamos en bus y subimos hasta el refugio. Llevar almuerzo y ropa de agua.",
                         gente["Javiera"], duracion=48, creado=ahora - timedelta(hours=8))
        mio = self.nuevo_aviso("Vóleibol en la playa de Maicolpué", "Vóleibol", "Playa Maicolpué",
                               hoy + timedelta(days=3), time(15, 0), 2, 8, 0, "", gente["Nicolás"],
                               duracion=48, creado=ahora - timedelta(hours=1))
        for aviso, quien in ((pichanga, "Nicolás"), (calculo, "Nicolás"), (mio, "Matías")):
            aviso["inscritos"].append({"nombre": gente[quien]["nombre"], "correo": gente[quien]["correo"]})
        self.comentar(pichanga, gente["Camila"], "¿Alguien trae pelota?", ahora - timedelta(minutes=40))
        self.comentar(pichanga, gente["Matías"], "Yo puedo llevar petos.", ahora - timedelta(minutes=25))
        self.comentar(catan, gente["Fernanda"], "Si alguien tiene Carcassonne, tráiganlo.",
                      ahora - timedelta(hours=1))
        calculo["denuncias"].append({"motivo": "Spam o publicidad", "comentario": "Ya hay otro igual",
                                     "correo": gente["Diego"]["correo"], "momento": ahora - timedelta(hours=1)})

    def nuevo_aviso(self, titulo, categoria, lugar, dia, hora, van, total, valor, detalles, organiza,
                    duracion=24, creado=None) -> dict:
        aviso = {"id": self.siguiente, "titulo": titulo, "categoria": categoria, "lugar": lugar, "dia": dia,
                 "hora": hora, "van": van, "total": total, "valor": valor, "detalles": detalles,
                 "organiza": organiza["nombre"], "correo_org": organiza["correo"], "duracion": duracion,
                 "creado": creado or datetime.now(), "inscritos": [], "comentarios": [], "denuncias": [],
                 "cancelado": False}
        self.siguiente += 1
        self.avisos.append(aviso)
        return aviso

    def comentar(self, aviso, persona, texto, momento=None) -> None:
        aviso["comentarios"].append({"id": self.siguiente, "nombre": persona["nombre"], "correo": persona["correo"],
                                     "texto": texto, "momento": momento or datetime.now()})
        self.siguiente += 1

    def aviso(self, aviso_id) -> dict | None:
        return next((a for a in self.avisos if a["id"] == aviso_id), None)

    def es_mio(self, aviso) -> bool:
        return bool(self.usuario) and aviso["correo_org"] == self.usuario["correo"]

    def me_uni(self, aviso) -> bool:
        return bool(self.usuario) and any(i["correo"] == self.usuario["correo"] for i in aviso["inscritos"])

    def inapropiadas(self, texto: str) -> list[str]:
        tokens = palabras_de(texto)
        unido = " " + " ".join(tokens) + " "
        encontradas = []
        for palabra in PALABRAS_BASE:
            if f" {palabra} " in unido and palabra not in encontradas:
                encontradas.append(palabra)
        for regla in self.reglas:
            frase = regla["palabra"].split()
            if not frase or regla["palabra"] in encontradas:
                continue
            if any(f" {e} " in unido for e in regla["excepto"]):
                continue
            for i in range(len(tokens) - len(frase) + 1):
                if tokens[i:i + len(frase)] != frase:
                    continue
                cerca = " " + " ".join(tokens[max(0, i - 3):i + len(frase) + 3]) + " "
                if not regla["cerca"] or any(f" {c} " in cerca for c in regla["cerca"]):
                    encontradas.append(regla["palabra"])
                    break
        return encontradas

    def revisar(self, campo: str, texto: str) -> list[str]:
        malas = self.inapropiadas(texto)
        if malas:
            quien = self.usuario["nombre"] if self.usuario else self.correo_pendiente
            self.bloqueados.insert(0, {"campo": campo, "texto": texto, "palabras": malas, "quien": quien,
                                       "momento": datetime.now()})
        return malas


def registrar_letras() -> None:
    carpeta = Path(__file__).resolve().parent.parent / "escritorio" / "joinin" / "assets" / "letras"
    try:
        if sys.platform.startswith("win"):
            for archivo in carpeta.glob("*.ttf"):
                ctypes.windll.gdi32.AddFontResourceExW(str(archivo), 0x10, 0)
        elif sys.platform.startswith("linux") and carpeta.exists():
            ctypes.CDLL("libfontconfig.so.1").FcConfigAppFontAddDir(None, str(carpeta).encode())
    except Exception:
        pass


def preparar_letras(raiz: tk.Tk):
    familias = set(tkfont.families(raiz))
    serif = next((x for x in ["Literata", "Georgia", "Cambria", "DejaVu Serif"] if x in familias), "TkDefaultFont")
    sans = next((x for x in ["Segoe UI", "Helvetica Neue", "Inter", "DejaVu Sans", "Arial"] if x in familias),
                "TkDefaultFont")

    class Letras:
        pass

    letras = Letras()
    for nombre, familia, tam, negrita, subrayado in (
            ("portada", serif, 34, True, False), ("h1", serif, 24, True, False), ("h2", serif, 16, True, False),
            ("h3", serif, 13, True, False), ("cifra", serif, 26, True, False), ("marca", serif, 17, True, False),
            ("texto", sans, 11, False, False), ("negrita", sans, 11, True, False), ("chico", sans, 9, False, False),
            ("chico_negrita", sans, 9, True, False), ("enlace", sans, 11, False, True),
            ("enlace_chico", sans, 9, False, True), ("boton", sans, 10, True, False)):
        setattr(letras, nombre, tkfont.Font(raiz, family=familia, size=tam, weight="bold" if negrita else "normal",
                                            underline=subrayado))
    letras.serif = serif
    raiz.option_add("*TCombobox*Listbox.font", letras.texto)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure("TCombobox", padding=(9, 7), fieldbackground=BLANCO, bordercolor=BORDE, arrowcolor=GRIS)
    estilo.map("TCombobox", fieldbackground=[("readonly", BLANCO)], selectbackground=[("readonly", BLANCO)],
               selectforeground=[("readonly", TINTA)])
    estilo.configure("Vertical.TScrollbar", background="#D3D8D0", troughcolor=PAPEL, bordercolor=PAPEL,
                     arrowcolor=GRIS, gripcount=0)
    return letras


def fondo(widget) -> str:
    try:
        return widget.cget("bg")
    except tk.TclError:
        return PAPEL


def redondeado(lienzo, x1, y1, x2, y2, r, **opciones):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    contorno = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2,
                x1, y2 - r, x1, y1 + r, x1, y1]
    return lienzo.create_polygon(contorno, smooth=True, **opciones)


ESTILOS = {
    "principal": (VERDE, BLANCO, VERDE, VERDE_OSCURO),
    "secundario": (BLANCO, TINTA, BORDE, SUAVE),
    "peligro": (BLANCO, ROJO, "#E2B5AB", ROJO_SUAVE),
    "destacado": (AMARILLO, TINTA, TINTA, "#F5C400"),
    "pastilla": (BLANCO, TINTA, LINEA, SUAVE),
    "pastilla_activa": (VERDE, BLANCO, VERDE, VERDE_OSCURO),
}


class Boton(tk.Canvas):

    def __init__(self, padre, texto, comando=None, estilo="principal", alto=38, radio=8, letra=None, ancho=None):
        self.letra = letra or L.boton
        self.texto, self.comando, self.estilo, self.radio = texto, comando, estilo, radio
        self.encima = False
        super().__init__(padre, width=ancho or self.letra.measure(texto) + 34, height=alto, bg=fondo(padre),
                         highlightthickness=0, bd=0, cursor="hand2")
        self.bind("<Enter>", lambda ev: self._encima(True))
        self.bind("<Leave>", lambda ev: self._encima(False))
        self.bind("<ButtonRelease-1>", lambda ev: self.invocar())
        self.bind("<Configure>", lambda ev: self._dibujar())
        self._dibujar()

    def invocar(self) -> None:
        if self.comando:
            self.comando()

    def _encima(self, valor) -> None:
        self.encima = valor
        self._dibujar()

    def _dibujar(self) -> None:
        self.delete("all")
        w = self.winfo_width() if self.winfo_width() > 1 else int(self["width"])
        h = self.winfo_height() if self.winfo_height() > 1 else int(self["height"])
        relleno, color, borde, encima = ESTILOS[self.estilo]
        redondeado(self, 1, 1, w - 2, h - 2, self.radio, fill=encima if self.encima else relleno, outline=borde)
        self.create_text(w / 2, h / 2, text=self.texto, fill=color, font=self.letra)


def opcion(padre, texto, elegida, comando=None) -> Boton:
    return Boton(padre, texto, comando, "pastilla_activa" if elegida else "pastilla", alto=32, radio=16,
                 letra=L.chico_negrita)


class Enlace(tk.Label):

    def __init__(self, padre, texto, comando=None, chico=False, color=VERDE):
        super().__init__(padre, text=texto, fg=color, bg=fondo(padre), cursor="hand2",
                         font=L.enlace_chico if chico else L.enlace)
        self.comando = comando
        self.bind("<Button-1>", lambda ev: self.invocar())

    def invocar(self) -> None:
        if self.comando:
            self.comando()


class Parrafo(tk.Label):

    def __init__(self, padre, texto="", letra=None, color=TINTA):
        super().__init__(padre, text=texto, font=letra or L.texto, fg=color, bg=fondo(padre), justify="left",
                         anchor="w")
        self.bind("<Configure>", lambda ev: self.configure(wraplength=max(ev.width - 2, 50)))


def titulo(padre, texto, nivel=1, color=TINTA) -> Parrafo:
    return Parrafo(padre, texto, {0: L.portada, 1: L.h1, 2: L.h2, 3: L.h3}[nivel], color)


def suave(padre, texto, chico=False) -> Parrafo:
    return Parrafo(padre, texto, L.chico if chico else L.texto, GRIS)


def error(padre) -> Parrafo:
    return Parrafo(padre, "", L.chico, ROJO)


def rotulo(padre, texto, arriba=0) -> None:
    tk.Label(padre, text=texto, font=L.chico_negrita, fg=TINTA, bg=fondo(padre), anchor="w").pack(
        fill="x", pady=(arriba, 5))


def marcado(padre, texto) -> tk.Label:
    return tk.Label(padre, text=texto, bg=RESALTE, fg=TINTA, padx=5, pady=1, font=L.negrita)


def etiqueta(padre, texto, color=VERDE, relleno=VERDE_SUAVE) -> tk.Label:
    return tk.Label(padre, text=texto, bg=relleno, fg=color, padx=7, pady=1, font=L.chico_negrita)


def separador(padre) -> tk.Frame:
    return tk.Frame(padre, height=1, bg=LINEA)


def caja(padre, color=SUAVE) -> tk.Frame:
    return tk.Frame(padre, bg=color, padx=16, pady=12)


def limpiar(marco) -> None:
    for hijo in marco.winfo_children():
        hijo.destroy()


class Campo(tk.Frame):

    def __init__(self, padre, ayuda="", oculto=False, ancho=20, al_enter=None, al_cambiar=None, largo=None):
        super().__init__(padre, bg=BLANCO, highlightthickness=1, highlightbackground=BORDE, highlightcolor=BORDE)
        self.ayuda, self.oculto, self.largo, self.al_cambiar = ayuda, oculto, largo, al_cambiar
        self.entrada = tk.Entry(self, relief="flat", bd=0, bg=BLANCO, fg=AYUDA, font=L.texto, width=ancho,
                                insertbackground=TINTA, highlightthickness=0)
        self.entrada.pack(fill="x", padx=10, ipady=7)
        self.entrada.insert(0, ayuda)
        self.entrada.bind("<FocusIn>", self._entrar)
        self.entrada.bind("<FocusOut>", self._salir)
        self.entrada.bind("<KeyRelease>", self._tecla)
        if al_enter:
            self.entrada.bind("<Return>", lambda ev: al_enter())

    def _escribiendo(self) -> None:
        self.entrada.configure(fg=TINTA, show="•" if self.oculto else "")

    def _entrar(self, evento=None) -> None:
        self.configure(highlightbackground=VERDE, highlightcolor=VERDE, highlightthickness=2)
        if self.entrada.cget("fg") == AYUDA:
            self.entrada.delete(0, "end")
            self._escribiendo()

    def _salir(self, evento=None) -> None:
        self.configure(highlightbackground=BORDE, highlightcolor=BORDE, highlightthickness=1)
        if not self.entrada.get():
            self.entrada.configure(fg=AYUDA, show="")
            self.entrada.insert(0, self.ayuda)

    def _tecla(self, evento=None) -> None:
        if self.largo and len(self.entrada.get()) > self.largo:
            self.entrada.delete(self.largo, "end")
        if self.al_cambiar:
            self.al_cambiar()

    @property
    def valor(self) -> str:
        return "" if self.entrada.cget("fg") == AYUDA else self.entrada.get()

    def poner(self, texto: str) -> None:
        self.entrada.delete(0, "end")
        if texto or self.focus_get() is self.entrada:
            self._escribiendo()
            self.entrada.insert(0, texto)
        else:
            self.entrada.configure(fg=AYUDA, show="")
            self.entrada.insert(0, self.ayuda)


class AreaTexto(tk.Frame):

    def __init__(self, padre, lineas=3, largo=None):
        super().__init__(padre, bg=BLANCO, highlightthickness=1, highlightbackground=BORDE, highlightcolor=VERDE)
        self.largo = largo
        self.texto = tk.Text(self, height=lineas, relief="flat", bd=0, bg=BLANCO, fg=TINTA, font=L.texto, padx=10,
                             pady=8, width=20, wrap="word", highlightthickness=0, insertbackground=TINTA)
        self.texto.pack(fill="both", expand=True)
        self.texto.bind("<KeyRelease>", self._tecla)

    def _tecla(self, evento=None) -> None:
        if self.largo and len(self.valor) > self.largo:
            self.texto.delete(f"1.0+{self.largo}c", "end")

    @property
    def valor(self) -> str:
        return self.texto.get("1.0", "end-1c")

    def poner(self, contenido: str) -> None:
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", contenido)


class Contador(tk.Frame):

    def __init__(self, padre, valor, minimo, maximo, al_cambiar=None):
        super().__init__(padre, bg=fondo(padre))
        self.valor, self.minimo, self.maximo, self.al_cambiar = valor, minimo, maximo, al_cambiar
        self.menos = Boton(self, "−", lambda: self.mover(-1), "secundario", ancho=38, letra=L.h3)
        self.menos.pack(side="left")
        self.numero = tk.Label(self, text=str(valor), width=3, font=L.h2, fg=TINTA, bg=fondo(padre))
        self.numero.pack(side="left", padx=4)
        self.mas = Boton(self, "+", lambda: self.mover(1), "secundario", ancho=38, letra=L.h3)
        self.mas.pack(side="left")

    def mover(self, paso) -> None:
        self.poner(self.valor + paso)
        if self.al_cambiar:
            self.al_cambiar()

    def poner(self, valor) -> None:
        self.valor = max(self.minimo, min(self.maximo, valor))
        self.numero.configure(text=str(self.valor))


class Pagina(tk.Frame):

    def __init__(self, padre, ancho_max=760):
        super().__init__(padre, bg=PAPEL)
        self.ancho_max = ancho_max
        self.lienzo = tk.Canvas(self, bg=PAPEL, highlightthickness=0, bd=0)
        self.barra = ttk.Scrollbar(self, orient="vertical", command=self.lienzo.yview)
        self.lienzo.configure(yscrollcommand=self.barra.set)
        self.barra.pack(side="right", fill="y")
        self.lienzo.pack(side="left", fill="both", expand=True)
        self.cuerpo = tk.Frame(self.lienzo, bg=PAPEL)
        self.ventana = self.lienzo.create_window(0, 26, window=self.cuerpo, anchor="nw")
        self.cuerpo.bind("<Configure>", lambda ev: self.lienzo.configure(
            scrollregion=(0, 0, self.lienzo.winfo_width(), self.cuerpo.winfo_reqheight() + 74)))
        self.lienzo.bind("<Configure>", self._ajustar)
        self.bind_all("<MouseWheel>", lambda ev: self._mover(-int(ev.delta / 120) * 3))
        self.bind_all("<Button-4>", lambda ev: self._mover(-3))
        self.bind_all("<Button-5>", lambda ev: self._mover(3))

    def _mover(self, lineas) -> None:
        try:
            self.lienzo.yview_scroll(lineas, "units")
        except tk.TclError:
            pass

    def _ajustar(self, evento) -> None:
        ancho = max(min(evento.width - 56, self.ancho_max), 300)
        self.lienzo.coords(self.ventana, (evento.width - ancho) // 2, 26)
        self.lienzo.itemconfigure(self.ventana, width=ancho)


def ficha(padre, tam=30) -> tk.Canvas:
    lienzo = tk.Canvas(padre, width=tam, height=tam, bg=fondo(padre), highlightthickness=0, bd=0)
    borde = max(2, round(tam / 16))
    redondeado(lienzo, borde / 2, borde / 2, tam - borde / 2, tam - borde / 2, tam * 0.28, fill=AMARILLO,
               outline=TINTA, width=borde)
    lienzo.create_text(tam / 2, tam / 2 + 1, text="+1", fill=TINTA, font=(L.serif, max(9, round(tam * 0.32)), "bold"))
    return lienzo


def puntos(padre, van, total, tam=9) -> tk.Canvas:
    total = max(total, 1)
    if total > 14:
        lienzo = tk.Canvas(padre, width=120, height=tam + 2, bg=fondo(padre), highlightthickness=0, bd=0)
        redondeado(lienzo, 1, 2, 119, tam, 4, fill=RESALTE, outline="#C9A600")
        lleno = round(120 * min(van, total) / total)
        if lleno > 2:
            redondeado(lienzo, 1, 2, lleno, tam, 4, fill=VERDE, outline=VERDE)
        return lienzo
    lienzo = tk.Canvas(padre, width=total * (tam + 4), height=tam + 2, bg=fondo(padre), highlightthickness=0, bd=0)
    for i in range(total):
        x = i * (tam + 4) + 1
        lleno = i < van
        lienzo.create_oval(x, 1, x + tam, tam + 1, fill=VERDE if lleno else RESALTE,
                           outline=VERDE if lleno else "#C9A600")
    return lienzo


def punto(padre, lleno) -> tk.Canvas:
    lienzo = tk.Canvas(padre, width=12, height=12, bg=fondo(padre), highlightthickness=0)
    lienzo.create_oval(1, 1, 11, 11, fill=VERDE if lleno else RESALTE, outline=VERDE if lleno else "#C9A600")
    return lienzo


def categoria(padre, nombre) -> tk.Frame:
    marco = tk.Frame(padre, bg=fondo(padre))
    tk.Frame(marco, width=9, height=9, bg=COLORES[nombre]).pack(side="left", padx=(0, 6), pady=(2, 0))
    tk.Label(marco, text=nombre, font=L.chico_negrita, fg=COLORES[nombre], bg=fondo(padre)).pack(side="left")
    return marco


def fila_aviso(padre, aviso, datos, al_abrir=None, nota=None) -> tk.Frame:
    fila = tk.Frame(padre, bg=PAPEL, cursor="hand2" if al_abrir else "")
    cuando = tk.Frame(fila, bg=PAPEL, width=78)
    cuando.pack(side="left", fill="y", padx=(4, 12), pady=14)
    cuando.pack_propagate(False)
    tk.Label(cuando, text=texto_dia(aviso["dia"]), font=L.negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(fill="x")
    tk.Label(cuando, text=aviso["hora"].strftime("%H:%M"), font=L.h3, fg=GRIS, bg=PAPEL, anchor="w").pack(fill="x")
    derecha = tk.Frame(fila, bg=PAPEL)
    derecha.pack(side="right", anchor="n", padx=(12, 4), pady=14)
    if aviso["cancelado"]:
        etiqueta(derecha, "Cancelado", ROJO, ROJO_SUAVE).pack(anchor="e")
    elif libres(aviso) == 0:
        etiqueta(derecha, "Completo").pack(anchor="e")
    else:
        marcado(derecha, texto_corto_faltan(libres(aviso))).pack(anchor="e")
    puntos(derecha, ocupados(aviso), aviso["total"]).pack(anchor="e", pady=(7, 3))
    tk.Label(derecha, text=f"{ocupados(aviso)} de {aviso['total']}", font=L.chico, fg=GRIS, bg=PAPEL).pack(anchor="e")
    medio = tk.Frame(fila, bg=PAPEL)
    medio.pack(side="left", fill="both", expand=True, pady=12)
    Parrafo(medio, aviso["titulo"], L.h3).pack(fill="x")
    linea = tk.Frame(medio, bg=PAPEL)
    linea.pack(fill="x", pady=(3, 0))
    categoria(linea, aviso["categoria"]).pack(side="left")
    tk.Label(linea, text=aviso["lugar"], font=L.chico, fg=GRIS, bg=PAPEL).pack(side="left", padx=(10, 0))
    pie = tk.Frame(medio, bg=PAPEL)
    pie.pack(fill="x", pady=(4, 0))
    tk.Label(pie, text=f"Organiza {aviso['organiza']}.  {texto_valor(aviso['valor'])}", font=L.chico, fg=GRIS,
             bg=PAPEL).pack(side="left")
    if datos.es_mio(aviso):
        etiqueta(pie, "Tu aviso", TINTA, AMARILLO).pack(side="left", padx=(8, 0))
    elif datos.me_uni(aviso):
        etiqueta(pie, "Ya estás dentro").pack(side="left", padx=(8, 0))
    if nota:
        cuadro = tk.Frame(medio, bg=SUAVE, padx=10, pady=6)
        cuadro.pack(fill="x", pady=(8, 0))
        tk.Label(cuadro, text=nota[0], font=L.chico_negrita, fg=TINTA, bg=SUAVE, anchor="w").pack(fill="x")
        tk.Label(cuadro, text=nota[1], font=L.chico, fg=GRIS, bg=SUAVE, anchor="w").pack(fill="x")
    if al_abrir:
        def enlazar(w):
            w.bind("<Button-1>", lambda ev: al_abrir(aviso), add="+")
            for hijo in w.winfo_children():
                enlazar(hijo)

        enlazar(fila)
    return fila


def lista(padre, avisos, datos, al_abrir=None, notas=None) -> None:
    separador(padre).pack(fill="x")
    for aviso in avisos:
        fila_aviso(padre, aviso, datos, al_abrir, notas(aviso) if notas else None).pack(fill="x")
        separador(padre).pack(fill="x")


def vacio(padre, encabezado, explicacion, accion=None) -> None:
    marco = tk.Frame(padre, bg=PAPEL, pady=30)
    marco.pack(fill="x")
    titulo(marco, encabezado, 2).pack(fill="x")
    suave(marco, explicacion).pack(fill="x", pady=(4, 0))
    if accion:
        Boton(marco, accion[0], accion[1]).pack(anchor="w", pady=(14, 0))


class JoinIn:

    def __init__(self, raiz: tk.Tk):
        self.raiz = raiz
        self.datos = Datos()
        self.actual = None
        self.numero = 1
        self.aviso_id = None
        self.volver_a = 4
        self.ultimo_publicado = None
        self.estados: dict[str, dict] = {}
        raiz.configure(bg=PAPEL)

        self.encabezado = tk.Frame(raiz, bg=PAPEL)
        fila = tk.Frame(self.encabezado, bg=PAPEL, padx=24, pady=12)
        fila.pack(fill="x")
        marca = tk.Frame(fila, bg=PAPEL, cursor="hand2")
        marca.pack(side="left")
        ficha(marca, 32).pack(side="left")
        tk.Label(marca, text="Join In", font=L.marca, fg=TINTA, bg=PAPEL).pack(side="left", padx=(10, 0))
        for w in (marca, *marca.winfo_children()):
            w.bind("<Button-1>", lambda ev: self.mostrar(4))
        self.secciones = {}
        nav = tk.Frame(fila, bg=PAPEL)
        nav.pack(side="left", padx=(36, 0))
        for numero, texto in ((4, "Avisos"), (8, "Mi buzón")):
            marco = tk.Frame(nav, bg=PAPEL)
            marco.pack(side="left", padx=(0, 22))
            rotulo_nav = tk.Label(marco, text=texto, font=L.texto, fg=TINTA, bg=PAPEL, cursor="hand2")
            rotulo_nav.pack()
            raya = tk.Frame(marco, height=2, bg=PAPEL)
            raya.pack(fill="x", pady=(3, 0))
            rotulo_nav.bind("<Button-1>", lambda ev, n=numero: self.mostrar(n))
            self.secciones[numero] = (rotulo_nav, raya)
        self.cuenta = tk.Label(fila, text="", font=L.texto, fg=TINTA, bg=PAPEL, cursor="hand2", padx=6)
        self.cuenta.pack(side="right")
        self.cuenta.bind("<Button-1>", lambda ev: self.menu_cuenta())
        Boton(fila, "+  Publicar un aviso", lambda: self.mostrar(6)).pack(side="right", padx=(0, 18))
        separador(self.encabezado).pack(fill="x")

        self.zona = tk.Frame(raiz, bg=PAPEL)
        self.zona.pack(fill="both", expand=True)
        self.mensaje = tk.Label(raiz, text="", bg=TINTA, fg=BLANCO, font=L.texto, padx=16, pady=9)
        self._id_mensaje = None

    def menu_cuenta(self) -> None:
        menu = tk.Menu(self.raiz, tearoff=False, bg=PAPEL, fg=TINTA, activebackground=VERDE_SUAVE,
                       activeforeground=TINTA, font=L.texto)
        if self.datos.usuario:
            menu.add_command(label=self.datos.usuario["nombre"], state="disabled")
            menu.add_separator()
        menu.add_command(label="Mi buzón", command=lambda: self.mostrar(8))
        menu.add_command(label="Administración", command=lambda: self.mostrar(10 if self.datos.es_admin else 9))
        menu.add_separator()
        menu.add_command(label="Cerrar sesión", command=self.cerrar_sesion)
        try:
            menu.tk_popup(self.cuenta.winfo_rootx(), self.cuenta.winfo_rooty() + self.cuenta.winfo_height() + 4)
        finally:
            menu.grab_release()

    def mostrar(self, numero: int) -> None:
        if numero > 3 and not self.datos.usuario:
            numero = 1
        if numero == 10 and not self.datos.es_admin:
            numero = 9
        if self.actual is not None:
            self.actual.destroy()
        self.numero = numero
        clase = VENTANAS[numero - 1]
        if clase.con_encabezado:
            if not self.encabezado.winfo_ismapped():
                self.encabezado.pack(fill="x", before=self.zona)
            for n, (texto, raya) in self.secciones.items():
                activa = n == clase.seccion
                texto.configure(font=L.negrita if activa else L.texto)
                raya.configure(bg=VERDE if activa else PAPEL)
            self.cuenta.configure(text=f"{self.datos.usuario['nombre'].split()[0]}  ▾")
        else:
            self.encabezado.pack_forget()
        self.actual = clase(self)
        self.actual.pack(fill="both", expand=True)
        self.raiz.title(f"{clase.nombre} - Join In")

    def abrir_aviso(self, aviso) -> None:
        self.aviso_id = aviso["id"]
        self.volver_a = self.numero if self.numero in (8, 10) else 4
        self.mostrar(5)

    def avisar(self, texto: str, es_error: bool = False) -> None:
        self.mensaje.configure(text=texto, bg=ROJO if es_error else TINTA)
        self.mensaje.place(relx=0.5, rely=1.0, y=-24, anchor="s")
        self.mensaje.lift()
        if self._id_mensaje:
            self.raiz.after_cancel(self._id_mensaje)
        self._id_mensaje = self.raiz.after(4000, self.mensaje.place_forget)

    def confirmar(self, encabezado, texto) -> bool:
        return messagebox.askyesno(encabezado, texto, parent=self.raiz)

    def copiar(self, texto: str, aviso: str) -> None:
        self.raiz.clipboard_clear()
        self.raiz.clipboard_append(texto)
        self.avisar(aviso)

    def invitacion(self, aviso) -> str:
        return "\n".join([f"¡Nos falta gente! {aviso['categoria']}: «{aviso['titulo']}»",
                          f"{texto_cuando(aviso)}, en {aviso['lugar']}.",
                          f"{texto_faltan(libres(aviso))}. {texto_valor(aviso['valor'])}.",
                          "Súmate desde Join In (estudiantes ULagos)."])

    def entrar(self, persona: dict) -> None:
        self.datos.usuario = {"nombre": persona["nombre"], "correo": persona["correo"]}
        self.datos.correo_pendiente = ""
        persona["usado"] = datetime.now()
        self.mostrar(4)
        self.avisar(f"Hola, {persona['nombre'].split()[0]}. Ya estás dentro.")

    def cerrar_sesion(self) -> None:
        if not self.confirmar("Cerrar sesión", "Para volver a entrar te pediremos un código nuevo.\n\n"
                                               "¿Cerrar sesión?"):
            return
        self.datos.usuario = None
        self.datos.es_admin = False
        self.estados.clear()
        self.mostrar(1)


class Ventana(tk.Frame):
    nombre = ""
    con_encabezado = True
    seccion = 0
    ancho = 760

    def __init__(self, app: JoinIn):
        super().__init__(app.zona, bg=PAPEL)
        self.app = app
        self.d = app.datos
        self.pagina = Pagina(self, self.ancho)
        self.pagina.pack(fill="both", expand=True)
        self.c = self.pagina.cuerpo
        self.construir()

    @property
    def estado(self) -> dict:
        return self.app.estados.setdefault(type(self).__name__, {})

    def ir(self, numero: int):
        return lambda *args: self.app.mostrar(numero)

    def construir(self) -> None:
        pass

    def rehacer(self) -> None:
        limpiar(self.c)
        self.construir()


def portada(padre, texto) -> None:
    tk.Frame(padre, height=40, bg=PAPEL).pack()
    ficha(padre, 58).pack(anchor="w")
    titulo(padre, "Join In", 0).pack(fill="x", pady=(14, 0))
    Parrafo(padre, texto, color=GRIS).pack(fill="x", pady=(6, 0))


def caja_ingreso(padre) -> tk.Frame:
    marco = tk.Frame(padre, bg=PAPEL, highlightthickness=1, highlightbackground=LINEA, highlightcolor=LINEA,
                     padx=24, pady=20)
    marco.pack(fill="x", pady=(28, 0))
    return marco


FRASE = ("¿Les falta uno pa' la pichanga?\n¿Buscas con quién estudiar?\n"
         "Publícalo en Join In y deja que se vengan a sumar.\nSolo estudiantes de la ULagos: tu U, tu lugar.")


class V01Ingreso(Ventana):
    nombre = "Ingreso"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, FRASE)
        marco = caja_ingreso(self.c)
        titulo(marco, "Entra con tu correo de la U", 2).pack(fill="x")
        suave(marco, "Te mandamos un código de 6 números. No necesitas contraseña.").pack(fill="x", pady=(4, 14))
        rotulo(marco, "Correo institucional")
        self.campo = Campo(marco, f"nombre@{DOMINIO}", al_enter=self.enviar)
        self.campo.pack(fill="x")
        self.error = error(marco)
        self.error.pack(fill="x", pady=(6, 0))
        Boton(marco, "Enviarme el código", self.enviar).pack(fill="x", pady=(8, 0))
        suave(self.c, "Después de esta vez, en este computador entras directo, sin código.", chico=True).pack(
            fill="x", pady=(12, 0))
        if self.d.correo_pendiente:
            self.campo.poner(self.d.correo_pendiente)

    def enviar(self) -> None:
        correo = self.campo.valor.strip().lower()
        if not correo:
            self.error.configure(text="Escribe tu correo institucional.")
        elif "@" not in correo or not correo.endswith("@" + DOMINIO):
            self.error.configure(text=f"Solo pueden entrar estudiantes de la ULagos: usa tu correo @{DOMINIO}.")
        elif not CORREO_VALIDO.match(correo):
            self.error.configure(text=f"Revisa tu correo: debe ser como nombre.apellido@{DOMINIO}, sin espacios "
                                      "ni tildes.")
        else:
            self.d.correo_pendiente = correo
            self.d.codigo = nuevo_codigo()
            self.d.intentos = 0
            self.app.mostrar(2)


class V02Codigo(Ventana):
    nombre = "Código"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, FRASE)
        marco = caja_ingreso(self.c)
        titulo(marco, "Revisa tu correo", 2).pack(fill="x")
        suave(marco, f"Mandamos un código a {self.d.correo_pendiente}. Vence en 10 minutos.").pack(
            fill="x", pady=(4, 14))
        correo = caja(marco)
        correo.pack(fill="x", pady=(0, 14))
        tk.Label(correo, text="Join In  <no-responder@joinin.cl>", font=L.chico_negrita, fg=TINTA, bg=SUAVE,
                 anchor="w").pack(fill="x")
        self.texto_codigo = tk.Label(correo, text="", font=L.texto, fg=TINTA, bg=SUAVE, anchor="w")
        self.texto_codigo.pack(fill="x", pady=(2, 0))
        self.mostrar_codigo()
        rotulo(marco, "Código")
        self.campo = Campo(marco, "123456", al_enter=self.entrar, largo=6)
        self.campo.pack(fill="x")
        self.error = error(marco)
        self.error.pack(fill="x", pady=(6, 0))
        Boton(marco, "Entrar", self.entrar).pack(fill="x", pady=(8, 0))
        otros = tk.Frame(marco, bg=PAPEL)
        otros.pack(fill="x", pady=(14, 0))
        Enlace(otros, "Cambiar el correo", self.ir(1), chico=True).pack(side="left")
        Enlace(otros, "Mandar otro código", self.otro_codigo, chico=True).pack(side="left", padx=(16, 0))

    def mostrar_codigo(self) -> None:
        self.texto_codigo.configure(text=f"Tu código para entrar a Join In es {self.d.codigo}")

    def otro_codigo(self) -> None:
        self.d.codigo = nuevo_codigo()
        self.d.intentos = 0
        self.mostrar_codigo()
        self.campo.poner("")
        self.error.configure(text="")
        self.app.avisar("Te mandamos un código nuevo.")

    def entrar(self) -> None:
        codigo = self.campo.valor.strip()
        if self.d.intentos >= INTENTOS_CODIGO:
            self.error.configure(text="Usaste todos los intentos. Pide otro código.")
            return
        if not (codigo.isdigit() and len(codigo) == 6):
            self.error.configure(text="El código tiene 6 números.")
            return
        if codigo != self.d.codigo:
            self.d.intentos += 1
            quedan = INTENTOS_CODIGO - self.d.intentos
            self.error.configure(text="El código no es correcto. " + (
                "Te queda 1 intento." if quedan == 1 else f"Te quedan {quedan} intentos." if quedan
                else "Pide otro código."))
            return
        persona = next((c for c in self.d.correos if c["correo"] == self.d.correo_pendiente), None)
        if persona:
            self.app.entrar(persona)
        else:
            self.app.mostrar(3)


class V03Nombre(Ventana):
    nombre = "Tu nombre"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, FRASE)
        marco = caja_ingreso(self.c)
        titulo(marco, "¿Cómo te llamas?", 2).pack(fill="x")
        suave(marco, "Es el nombre que verán los demás cuando te sumes a algo o comentes. Tu correo no lo ve "
                     "nadie.").pack(fill="x", pady=(4, 14))
        rotulo(marco, "Nombre y apellido")
        self.campo = Campo(marco, "Ej: Camila Rojas", al_enter=self.listo, largo=40)
        self.campo.pack(fill="x")
        self.error = error(marco)
        self.error.pack(fill="x", pady=(6, 0))
        Boton(marco, "Listo, entrar", self.listo).pack(fill="x", pady=(8, 0))

    def listo(self) -> None:
        nombre = " ".join(self.campo.valor.split())
        if len(nombre) < 2:
            self.error.configure(text="Escribe tu nombre (al menos 2 letras).")
        elif not NOMBRE_VALIDO.match(nombre):
            self.error.configure(text="Usa solo letras y espacios.")
        elif self.d.revisar("Nombre", nombre):
            self.error.configure(text="Ese nombre tiene palabras inapropiadas. Escribe tu nombre real.")
        else:
            persona = {"nombre": nombre.title(), "correo": self.d.correo_pendiente, "usado": datetime.now()}
            self.d.correos.append(persona)
            self.app.entrar(persona)


class V04Avisos(Ventana):
    nombre = "Avisos"
    seccion = 4

    def construir(self) -> None:
        hora = datetime.now().hour
        saludo = "Buenos días" if 5 <= hora < 12 else "Buenas tardes" if 12 <= hora < 20 else "Buenas noches"
        titulo(self.c, f"{saludo}, {self.d.usuario['nombre'].split()[0]}", 1).pack(fill="x")
        avisos = sorted((a for a in self.d.avisos if abierto(a)), key=inicio_de)
        n = len(avisos)
        if n == 0:
            texto = "Ahora no hay avisos abiertos."
        else:
            cuantos = "Hay 1 aviso abierto." if n == 1 else f"Hay {n} avisos abiertos."
            texto = cuantos + " Haz clic en uno para ver de qué se trata y sumarte."
        suave(self.c, texto).pack(fill="x", pady=(4, 0))
        filtro = self.estado.get("filtro")
        if filtro and not any(a["categoria"] == filtro for a in avisos):
            filtro = self.estado["filtro"] = None
        if n:
            filtros = tk.Frame(self.c, bg=PAPEL)
            filtros.pack(fill="x", pady=(18, 10))
            categorias = [None] + [c for c in COLORES if any(a["categoria"] == c for a in avisos)]
            fila = None
            for i, cat in enumerate(categorias):
                if i % 6 == 0:
                    fila = tk.Frame(filtros, bg=PAPEL)
                    fila.pack(fill="x", pady=(0, 6))
                cuantos = n if cat is None else sum(a["categoria"] == cat for a in avisos)
                opcion(fila, f"{cat or 'Todos'} ({cuantos})", cat == filtro,
                       lambda k=cat: self.elegir(k)).pack(side="left", padx=(0, 6))
        visibles = [a for a in avisos if filtro in (None, a["categoria"])]
        if not visibles:
            vacio(self.c, "No hay avisos abiertos", "Sé el primero: publica lo que te falta y deja que el resto "
                                                    "se sume.", ("Publicar un aviso", self.ir(6)))
            return
        lista(self.c, visibles, self.d, self.app.abrir_aviso)

    def elegir(self, cat) -> None:
        self.estado["filtro"] = cat
        self.rehacer()


class VentanaDenuncia(tk.Toplevel):

    def __init__(self, app: JoinIn, aviso: dict, al_terminar):
        super().__init__(app.raiz, bg=PAPEL, padx=26, pady=22)
        self.app, self.aviso, self.al_terminar = app, aviso, al_terminar
        self.title("Denunciar aviso")
        self.transient(app.raiz)
        self.resizable(False, False)
        tk.Label(self, text="¿Qué pasa con este aviso?", font=L.h2, bg=PAPEL, fg=TINTA).pack(anchor="w")
        tk.Label(self, text="La administración lo revisa. Quien lo publicó no sabe quién lo denunció.",
                 font=L.chico, bg=PAPEL, fg=GRIS).pack(anchor="w", pady=(2, 12))
        self.motivo = tk.StringVar(self, value=MOTIVOS[0])
        for motivo in MOTIVOS:
            tk.Radiobutton(self, text=motivo, value=motivo, variable=self.motivo, bg=PAPEL, fg=TINTA,
                           activebackground=PAPEL, selectcolor=BLANCO, font=L.texto, anchor="w",
                           highlightthickness=0).pack(fill="x")
        rotulo(self, "Cuéntanos más (opcional)", arriba=14)
        self.comentario = AreaTexto(self, 3, largo=300)
        self.comentario.pack(fill="x")
        botones = tk.Frame(self, bg=PAPEL)
        botones.pack(fill="x", pady=(16, 0))
        Boton(botones, "Enviar denuncia", self.enviar).pack(side="right")
        Boton(botones, "Cancelar", self.destroy, "secundario").pack(side="right", padx=(0, 10))

    def enviar(self) -> None:
        self.aviso["denuncias"].append({"motivo": self.motivo.get(), "comentario": self.comentario.valor.strip(),
                                        "correo": self.app.datos.usuario["correo"], "momento": datetime.now()})
        if len({d["correo"] for d in self.aviso["denuncias"]}) >= MAX_DENUNCIAS:
            self.aviso["cancelado"] = True
        self.destroy()
        self.al_terminar()


class V05Aviso(Ventana):
    nombre = "Detalle del aviso"
    seccion = 4

    def construir(self) -> None:
        destino = self.app.volver_a
        volver = {8: "← Volver a Mi buzón", 10: "← Volver a la administración"}.get(destino, "← Volver a los avisos")
        Enlace(self.c, volver, self.ir(destino), chico=True).pack(anchor="w")
        a = self.d.aviso(self.app.aviso_id)
        if a is None and self.app.aviso_id is None and self.d.avisos:
            a = self.d.avisos[0]
        if a is None:
            vacio(self.c, "Este aviso ya no existe", "Lo borraron. Mira los otros avisos abiertos.",
                  ("Ver los avisos", self.ir(4)))
            return
        self.a = a
        categoria(self.c, a["categoria"]).pack(anchor="w", pady=(14, 0))
        titulo(self.c, a["titulo"], 1).pack(fill="x", pady=(6, 0))
        suave(self.c, f"Organiza {a['organiza']}. Publicado {texto_hace(a['creado'])}.").pack(fill="x", pady=(2, 0))
        datos = caja(self.c)
        datos.pack(fill="x", pady=(18, 0))
        filas = [("Cuándo", texto_cuando(a), None), ("Dónde", a["lugar"], ("Cómo llegar", self.como_llegar)),
                 ("Costo", texto_valor(a["valor"]), None)]
        if abierto(a):
            filas.append(("Aviso", texto_falta_tiempo(cierre_de(a)) + ".", None))
        for i, (nombre, valor, enlace) in enumerate(filas):
            fila = tk.Frame(datos, bg=SUAVE)
            fila.pack(fill="x", pady=(0 if i == 0 else 8, 0))
            tk.Label(fila, text=nombre, width=9, anchor="w", font=L.chico_negrita, fg=GRIS, bg=SUAVE).pack(side="left")
            tk.Label(fila, text=valor, font=L.texto, fg=TINTA, bg=SUAVE).pack(side="left")
            if enlace:
                Enlace(fila, enlace[0], enlace[1], chico=True).pack(side="right")
        if a["detalles"]:
            titulo(self.c, "Detalles", 2).pack(fill="x", pady=(24, 0))
            Parrafo(self.c, a["detalles"]).pack(fill="x", pady=(4, 0))
        self._quienes()
        self._acciones()
        self._comentarios()

    def _quienes(self) -> None:
        a = self.a
        cabeza = tk.Frame(self.c, bg=PAPEL)
        cabeza.pack(fill="x", pady=(26, 0))
        tk.Label(cabeza, text="Quiénes van", font=L.h2, fg=TINTA, bg=PAPEL).pack(side="left")
        if libres(a) and not a["cancelado"]:
            marcado(cabeza, texto_faltan(libres(a))).pack(side="right", pady=(4, 0))
        tk.Label(cabeza, text=f"{ocupados(a)} de {a['total']}", font=L.chico, fg=GRIS, bg=PAPEL).pack(
            side="right", padx=(0, 10), pady=(6, 0))
        tu = " (tú)" if self.d.es_mio(a) else ""
        lineas = [(f"{a['organiza']}{tu}, organiza", True)]
        amigos = a["van"] - 1
        if amigos:
            nombre = a["organiza"].split()[0]
            lineas.append((f"1 persona que viene con {nombre}" if amigos == 1
                           else f"{amigos} personas que vienen con {nombre}", True))
        for persona in a["inscritos"]:
            tu = " (tú)" if persona["correo"] == self.d.usuario["correo"] else ""
            lineas.append((persona["nombre"] + tu, True))
        if libres(a) and not a["cancelado"]:
            lineas.append(("1 lugar libre" if libres(a) == 1 else f"{libres(a)} lugares libres", False))
        for texto, lleno in lineas:
            fila = tk.Frame(self.c, bg=PAPEL)
            fila.pack(fill="x", pady=2)
            punto(fila, lleno).pack(side="left", padx=(0, 10))
            tk.Label(fila, text=texto, font=L.texto, fg=TINTA if lleno else GRIS, bg=PAPEL).pack(side="left")

    def _acciones(self) -> None:
        a = self.a
        if a["cancelado"] or not abierto(a):
            nota = caja(self.c, ROJO_SUAVE if a["cancelado"] else SUAVE)
            nota.pack(fill="x", pady=(20, 0))
            if a["cancelado"]:
                principal = "Este aviso se canceló. Ya no aparece en la lista."
            elif libres(a) == 0:
                principal = "Grupo completo. Ya están todos los que necesitaban."
            else:
                principal = "Este aviso se cerró y ya no recibe más gente."
            tk.Label(nota, text=principal, font=L.negrita, bg=nota["bg"], fg=TINTA, anchor="w").pack(fill="x")
        if a["cancelado"]:
            return
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(20, 0))
        if self.d.es_mio(a):
            Boton(botones, "Copiar invitación", self.invitar, "secundario").pack(side="left")
            Boton(botones, "Eliminar aviso", self.eliminar, "peligro").pack(side="left", padx=(10, 0))
            suave(self.c, "Este aviso es tuyo. Lo ves en «Mi buzón» aunque se llene o se cierre.", chico=True).pack(
                fill="x", pady=(8, 0))
            return
        if self.d.me_uni(a):
            etiqueta(botones, "Ya estás dentro").pack(side="left", padx=(0, 12))
            Boton(botones, "Salirme", self.salirme, "secundario").pack(side="left")
            Boton(botones, "Copiar invitación", self.invitar, "secundario").pack(side="left", padx=(10, 0))
        elif abierto(a):
            Boton(botones, "Me sumo", self.sumarme, "destacado", alto=42, letra=L.negrita, ancho=150).pack(side="left")
            Boton(botones, "Copiar invitación", self.invitar, "secundario", alto=42).pack(side="left", padx=(10, 0))
        Enlace(botones, "Denunciar este aviso", self.denunciar, chico=True, color=GRIS).pack(side="right")

    def _comentarios(self) -> None:
        a = self.a
        separador(self.c).pack(fill="x", pady=(30, 0))
        n = len(a["comentarios"])
        titulo(self.c, f"Comentarios ({n})" if n else "Comentarios", 2).pack(fill="x", pady=(20, 0))
        if not n:
            suave(self.c, "Todavía no hay comentarios. Pregunta lo que necesites saber.").pack(fill="x", pady=(4, 0))
        for comentario in a["comentarios"]:
            bloque = tk.Frame(self.c, bg=PAPEL)
            bloque.pack(fill="x", pady=(12, 0))
            cabeza = tk.Frame(bloque, bg=PAPEL)
            cabeza.pack(fill="x")
            tk.Label(cabeza, text=comentario["nombre"], font=L.negrita, fg=TINTA, bg=PAPEL).pack(side="left")
            if comentario["correo"] == a["correo_org"]:
                etiqueta(cabeza, "organiza").pack(side="left", padx=(8, 0))
            tk.Label(cabeza, text=texto_hace(comentario["momento"]), font=L.chico, fg=GRIS, bg=PAPEL).pack(
                side="left", padx=(8, 0))
            if comentario["correo"] == self.d.usuario["correo"] or self.d.es_admin:
                Enlace(cabeza, "Borrar", lambda c=comentario: self.borrar_comentario(c), chico=True,
                       color=GRIS).pack(side="right")
            Parrafo(bloque, comentario["texto"]).pack(fill="x", pady=(2, 0))
        if a["cancelado"]:
            return
        rotulo(self.c, "Escribe un comentario", arriba=20)
        self.campo = AreaTexto(self.c, 3, largo=MAX_COMENTARIO)
        self.campo.pack(fill="x")
        pie = tk.Frame(self.c, bg=PAPEL)
        pie.pack(fill="x", pady=(8, 0))
        suave(pie, f"Máximo {MAX_COMENTARIO} caracteres. Se ve con tu nombre.", chico=True).pack(side="left")
        Boton(pie, "Comentar", self.comentar).pack(side="right")

    def como_llegar(self) -> None:
        webbrowser.open("https://www.google.com/maps/search/?api=1&query=" + quote_plus(self.a["lugar"] + ", Osorno"))
        self.app.avisar("Abrimos el mapa en tu navegador.")

    def invitar(self) -> None:
        self.app.copiar(self.app.invitacion(self.a), "Copiamos la invitación. Pégala en WhatsApp o donde quieras.")

    def sumarme(self) -> None:
        if not abierto(self.a):
            self.app.avisar("Este aviso ya no recibe más gente.", True)
        else:
            self.a["inscritos"].append(dict(self.d.usuario))
            completo = " ¡Con eso se completó el grupo!" if libres(self.a) == 0 else ""
            self.app.avisar(f"¡Listo, te sumaste! Te esperan {texto_cuando(self.a).lower()}.{completo}")
        self.rehacer()

    def salirme(self) -> None:
        if self.app.confirmar("Salirte del aviso", "Tu lugar queda libre para otra persona.\n\n¿Te sales?"):
            self.a["inscritos"] = [i for i in self.a["inscritos"] if i["correo"] != self.d.usuario["correo"]]
            self.app.avisar("Te saliste. Tu lugar quedó libre.")
            self.rehacer()

    def eliminar(self) -> None:
        if self.app.confirmar("Eliminar aviso", "Sale de la lista y a quienes se sumaron les aparecerá como "
                                                "cancelado.\n\n¿Eliminarlo?"):
            self.a["cancelado"] = True
            self.app.avisar("Eliminaste el aviso.")
            self.rehacer()

    def denunciar(self) -> None:
        if any(d["correo"] == self.d.usuario["correo"] for d in self.a["denuncias"]):
            self.app.avisar("Ya denunciaste este aviso. La administración lo va a revisar.")
            return

        def listo():
            self.app.avisar("Gracias. La administración va a revisar el aviso.")
            self.rehacer()

        VentanaDenuncia(self.app, self.a, listo)

    def comentar(self) -> None:
        texto = " ".join(self.campo.valor.split())
        if not texto:
            self.app.avisar("Escribe algo antes de comentar.", True)
            return
        malas = self.d.revisar("Comentario", texto)
        if malas:
            self.app.avisar("Tu comentario tiene palabras inapropiadas (" + ", ".join(f"«{m}»" for m in malas) +
                            "). Cámbialas para publicarlo.", True)
            return
        self.d.comentar(self.a, self.d.usuario, texto)
        self.app.avisar("Comentario publicado.")
        self.rehacer()

    def borrar_comentario(self, comentario) -> None:
        if self.app.confirmar("Borrar comentario", "¿Borrar este comentario?"):
            self.a["comentarios"].remove(comentario)
            self.app.avisar("Comentario borrado.")
            self.rehacer()


class V06Publicar(Ventana):
    nombre = "Publicar un aviso"

    def seccion_form(self, texto, ayuda="") -> tk.Frame:
        separador(self.c).pack(fill="x", pady=(26, 0))
        titulo(self.c, texto, 2).pack(fill="x", pady=(18, 0))
        if ayuda:
            suave(self.c, ayuda, chico=True).pack(fill="x", pady=(2, 0))
        marco = tk.Frame(self.c, bg=PAPEL)
        marco.pack(fill="x", pady=(12, 0))
        return marco

    def construir(self) -> None:
        self.tipo = "Fútbol"
        self.duracion = 24
        self.con_costo = False
        self.direccion = ""
        self.dias = [date.today() + timedelta(days=i) for i in range(30)]
        Enlace(self.c, "← Volver a los avisos", self.ir(4), chico=True).pack(anchor="w")
        titulo(self.c, "Publicar un aviso", 1).pack(fill="x", pady=(10, 0))
        suave(self.c, "Cuéntale al resto qué van a hacer y cuántos les faltan. Lo verán todos los estudiantes de la "
                      "ULagos que usan Join In.").pack(fill="x", pady=(4, 0))

        q = self.seccion_form("¿Qué van a hacer?")
        rotulo(q, "Categoría")
        self.categorias = tk.Frame(q, bg=PAPEL)
        self.categorias.pack(fill="x")
        self.pintar_categorias()
        rotulo(q, "Título", arriba=10)
        self.campo_titulo = Campo(q, "Ej: Pichanga 7 vs 7, nos falta uno", al_cambiar=self.previa, largo=80)
        self.campo_titulo.pack(fill="x")
        rotulo(q, "Detalles (opcional)", arriba=14)
        self.detalles = AreaTexto(q, 3, largo=500)
        self.detalles.pack(fill="x")

        q = self.seccion_form("¿Cuándo?")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        col = tk.Frame(fila, bg=PAPEL)
        col.pack(side="left", padx=(0, 18))
        rotulo(col, "Día")
        self.dia = ttk.Combobox(col, values=[texto_dia_largo(d) for d in self.dias], state="readonly", width=22,
                                font=L.texto)
        self.dia.pack(anchor="w")
        col = tk.Frame(fila, bg=PAPEL)
        col.pack(side="left")
        rotulo(col, "Hora")
        self.hora = ttk.Combobox(col, values=[f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)],
                                 state="readonly", width=8, font=L.texto)
        self.hora.pack(anchor="w")
        propuesta = datetime.now() + timedelta(hours=2)
        self.dia.current((propuesta.date() - date.today()).days)
        self.hora.set(f"{propuesta.hour:02d}:00")
        for selector in (self.dia, self.hora):
            selector.bind("<<ComboboxSelected>>", lambda ev: self.previa())
        rotulo(q, "El aviso dura", arriba=14)
        self.duraciones = tk.Frame(q, bg=PAPEL)
        self.duraciones.pack(fill="x")
        self.pintar_duracion()
        suave(q, "Se cierra solo cuando se cumple ese tiempo o cuando llega la hora, lo que pase primero.",
              chico=True).pack(fill="x", pady=(6, 0))

        q = self.seccion_form("¿Dónde?", "Escríbelo como lo diría cualquiera, o búscalo entre los lugares de Osorno.")
        rotulo(q, "Lugar")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        Boton(fila, "Buscar lugar", self.buscar, "secundario", alto=40).pack(side="right", padx=(10, 0))
        self.lugar = Campo(fila, "Ej: Cancha sintética Campus Chuyaca", al_cambiar=self.escribiendo_lugar,
                           al_enter=self.buscar, largo=120)
        self.lugar.pack(side="left", fill="x", expand=True)
        self.resultados = tk.Frame(q, bg=PAPEL)
        self.resultados.pack(fill="x")

        q = self.seccion_form("¿Cuántos son?", f"Cuenta a todos, contigo incluido (máximo {MAX_PERSONAS}).")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        col = tk.Frame(fila, bg=PAPEL)
        col.pack(side="left", padx=(0, 36))
        rotulo(col, "Ya somos")
        self.actuales = Contador(col, 1, 1, MAX_PERSONAS - 1, self.cambio_personas)
        self.actuales.pack(anchor="w")
        col = tk.Frame(fila, bg=PAPEL)
        col.pack(side="left")
        rotulo(col, "Necesitamos en total")
        self.necesarias = Contador(col, 4, 2, MAX_PERSONAS, self.cambio_personas)
        self.necesarias.pack(anchor="w")
        self.faltan = tk.Frame(q, bg=PAPEL)
        self.faltan.pack(fill="x", pady=(12, 0))

        q = self.seccion_form("¿Tiene costo?", "Si hay que pagar algo (la cancha, la entrada, el bus), cuánto le toca "
                                               "a cada uno.")
        self.costos = tk.Frame(q, bg=PAPEL)
        self.costos.pack(fill="x")
        self.fila_valor = tk.Frame(q, bg=PAPEL)
        tk.Label(self.fila_valor, text="$", font=L.h3, fg=TINTA, bg=PAPEL).pack(side="left", padx=(0, 6))
        self.valor = Campo(self.fila_valor, "2.000", ancho=10, al_cambiar=self.previa, largo=9)
        self.valor.pack(side="left")
        tk.Label(self.fila_valor, text="por persona", font=L.texto, fg=GRIS, bg=PAPEL).pack(side="left", padx=(8, 0))
        self.pintar_costo()

        separador(self.c).pack(fill="x", pady=(26, 0))
        titulo(self.c, "Así se verá en la lista", 2).pack(fill="x", pady=(18, 8))
        self.vista = tk.Frame(self.c, bg=PAPEL)
        self.vista.pack(fill="x")
        self.error = Parrafo(self.c, "", L.texto, ROJO)
        self.error.pack(fill="x", pady=(14, 0))
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(8, 10))
        Boton(botones, "Publicar aviso", self.publicar, alto=42, letra=L.negrita, ancho=170).pack(side="left")
        Enlace(botones, "Cancelar", self.cancelar, color=GRIS).pack(side="left", padx=(16, 0))
        self.cambio_personas()

    def pintar_categorias(self) -> None:
        limpiar(self.categorias)
        nombres = list(COLORES)
        for grupo in (nombres[:5], nombres[5:]):
            fila = tk.Frame(self.categorias, bg=PAPEL)
            fila.pack(fill="x", pady=(0, 6))
            for nombre in grupo:
                opcion(fila, nombre, nombre == self.tipo, lambda n=nombre: self.elegir(n)).pack(side="left",
                                                                                                padx=(0, 6))

    def elegir(self, nombre) -> None:
        self.tipo = nombre
        self.pintar_categorias()
        self.previa()

    def pintar_duracion(self) -> None:
        limpiar(self.duraciones)
        for horas in (24, 48):
            opcion(self.duraciones, f"{horas} horas", horas == self.duracion,
                   lambda h=horas: self.elegir_duracion(h)).pack(side="left", padx=(0, 6))

    def elegir_duracion(self, horas) -> None:
        self.duracion = horas
        self.pintar_duracion()

    def pintar_costo(self) -> None:
        limpiar(self.costos)
        opcion(self.costos, "Gratis", not self.con_costo, lambda: self.elegir_costo(False)).pack(side="left",
                                                                                                padx=(0, 6))
        opcion(self.costos, "Con costo", self.con_costo, lambda: self.elegir_costo(True)).pack(side="left")
        if self.con_costo:
            self.fila_valor.pack(fill="x", pady=(12, 0))
        else:
            self.fila_valor.pack_forget()

    def elegir_costo(self, con_costo) -> None:
        self.con_costo = con_costo
        self.pintar_costo()
        self.previa()

    def cambio_personas(self) -> None:
        if self.necesarias.valor <= self.actuales.valor:
            self.necesarias.poner(self.actuales.valor + 1)
        limpiar(self.faltan)
        marcado(self.faltan, texto_faltan(self.necesarias.valor - self.actuales.valor)).pack(side="left")
        puntos(self.faltan, self.actuales.valor, self.necesarias.valor).pack(side="left", padx=(12, 0), pady=(4, 0))
        self.previa()

    def escribiendo_lugar(self) -> None:
        if self.direccion:
            self.direccion = ""
            limpiar(self.resultados)
        self.previa()

    def buscar(self) -> None:
        limpiar(self.resultados)
        consulta = palabras_de(self.lugar.valor)
        encontrados = [x for x in LUGARES if all(p in sin_tildes(x[0] + " " + x[1]) for p in consulta)]
        cuadro = caja(self.resultados)
        cuadro.pack(fill="x", pady=(10, 0))
        if not encontrados:
            Parrafo(cuadro, "No encontramos ese lugar en Osorno. Prueba con otras palabras o déjalo escrito tal "
                            "cual: también sirve.", color=GRIS).pack(fill="x")
            return
        tk.Label(cuadro, text="Elige uno:", font=L.chico_negrita, fg=TINTA, bg=SUAVE, anchor="w").pack(fill="x")
        for nombre, direccion in encontrados:
            fila = tk.Frame(cuadro, bg=SUAVE)
            fila.pack(fill="x", pady=(4, 0))
            Enlace(fila, nombre, lambda n=nombre, d=direccion: self.elegir_lugar(n, d)).pack(side="left")
            tk.Label(fila, text=direccion, font=L.chico, fg=GRIS, bg=SUAVE).pack(side="left", padx=(10, 0))

    def elegir_lugar(self, nombre, direccion) -> None:
        self.lugar.poner(nombre)
        self.direccion = direccion
        limpiar(self.resultados)
        fila = tk.Frame(self.resultados, bg=PAPEL)
        fila.pack(fill="x", pady=(8, 0))
        etiqueta(fila, f"Lugar encontrado: {direccion}").pack(side="left")
        self.previa()

    def fecha(self) -> tuple[date, time]:
        hora, minuto = (int(x) for x in self.hora.get().split(":"))
        return self.dias[max(self.dia.current(), 0)], time(hora, minuto)

    def previa(self) -> None:
        if not hasattr(self, "vista"):
            return
        limpiar(self.vista)
        dia, hora = self.fecha()
        ejemplo = {"titulo": self.campo_titulo.valor.strip() or "Tu título", "categoria": self.tipo,
                   "lugar": self.lugar.valor.strip() or "El lugar", "dia": dia, "hora": hora,
                   "van": self.actuales.valor, "total": self.necesarias.valor,
                   "valor": (leer_valor(self.valor.valor) or 0) if self.con_costo else 0,
                   "organiza": self.d.usuario["nombre"], "correo_org": self.d.usuario["correo"], "inscritos": [],
                   "cancelado": False}
        lista(self.vista, [ejemplo], self.d)

    def cancelar(self) -> None:
        escrito = self.campo_titulo.valor.strip() or self.lugar.valor.strip() or self.detalles.valor.strip()
        if not escrito or self.app.confirmar("Descartar aviso", "Se pierde lo que escribiste.\n\n¿Descartarlo?"):
            self.app.mostrar(4)

    def publicar(self) -> None:
        titulo_aviso = " ".join(self.campo_titulo.valor.split())
        lugar = " ".join(self.lugar.valor.split())
        detalles = self.detalles.valor.strip()
        dia, hora = self.fecha()
        valor = 0
        if len(titulo_aviso) < 3:
            self.error.configure(text="Escribe un título de al menos 3 letras.")
            return
        if len(lugar) < 3:
            self.error.configure(text="Escribe dónde va a ser.")
            return
        if datetime.combine(dia, hora) <= datetime.now() + timedelta(minutes=15):
            self.error.configure(text="Elige una hora que falte al menos 15 minutos, para que alguien alcance a "
                                      "llegar.")
            return
        if self.con_costo:
            valor = leer_valor(self.valor.valor)
            if not valor:
                self.error.configure(text="Escribe cuánto paga cada persona (solo números), o elige «Gratis».")
                return
            if valor > MAX_VALOR:
                self.error.configure(text=f"El costo máximo es {texto_valor(MAX_VALOR)}.")
                return
        for campo, texto in (("Título", titulo_aviso), ("Lugar", lugar), ("Detalles", detalles)):
            malas = self.d.revisar(campo, texto) if texto else []
            if malas:
                self.error.configure(text=f"{campo}: tiene palabras inapropiadas (" +
                                          ", ".join(f"«{m}»" for m in malas) + "). Cámbialas para poder publicar.")
                return
        aviso = self.d.nuevo_aviso(titulo_aviso, self.tipo, lugar, dia, hora, self.actuales.valor,
                                   self.necesarias.valor, valor, detalles, self.d.usuario, self.duracion)
        self.app.ultimo_publicado = aviso["id"]
        self.app.mostrar(7)


class V07Publicado(Ventana):
    nombre = "Aviso publicado"

    def construir(self) -> None:
        a = self.d.aviso(self.app.ultimo_publicado)
        if a is None and self.app.ultimo_publicado is None:
            a = next((x for x in reversed(self.d.avisos) if self.d.es_mio(x)), None)
        if a is None:
            vacio(self.c, "Ese aviso ya no existe", "Puedes publicar uno nuevo cuando quieras.",
                  ("Publicar un aviso", self.ir(6)))
            return
        titulo(self.c, "Publicar un aviso", 1).pack(fill="x")
        cuadro = caja(self.c, VERDE_SUAVE)
        cuadro.pack(fill="x", pady=(20, 18))
        tk.Label(cuadro, text="¡Listo, tu aviso está publicado!", font=L.h2, fg=VERDE, bg=VERDE_SUAVE,
                 anchor="w").pack(fill="x")
        Parrafo(cuadro, "Ya aparece en la lista para todos. En «Mi buzón» ves cómo se va llenando. Si quieres que se "
                        "llene más rápido, copia la invitación y mándala a tus grupos.").pack(fill="x", pady=(4, 0))
        lista(self.c, [a], self.d)
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(18, 0))
        Boton(botones, "Ver el aviso", lambda: self.app.abrir_aviso(a)).pack(side="left")
        Boton(botones, "Copiar invitación", lambda: self.app.copiar(
            self.app.invitacion(a), "Copiamos la invitación. Pégala en WhatsApp o donde quieras."),
              "secundario").pack(side="left", padx=(10, 0))
        Boton(botones, "Publicar otro", self.ir(6), "secundario").pack(side="left", padx=(10, 0))
        Enlace(botones, "Volver a los avisos", self.ir(4)).pack(side="left", padx=(16, 0))


class V08Buzon(Ventana):
    nombre = "Mi buzón"
    seccion = 8

    def construir(self) -> None:
        pestana = self.estado.setdefault("pestana", "me_uni")
        titulo(self.c, "Mi buzón", 1).pack(fill="x")
        suave(self.c, "Los avisos a los que te sumaste y los que publicaste, aunque ya no estén en la lista.").pack(
            fill="x", pady=(4, 0))
        me_uni = [a for a in self.d.avisos if self.d.me_uni(a)]
        organizo = [a for a in self.d.avisos if self.d.es_mio(a)]
        pestanas = tk.Frame(self.c, bg=PAPEL)
        pestanas.pack(fill="x", pady=(18, 16))
        opcion(pestanas, f"Me sumé ({len(me_uni)})", pestana == "me_uni", lambda: self.cambiar("me_uni")).pack(
            side="left", padx=(0, 6))
        opcion(pestanas, f"Organizo ({len(organizo)})", pestana == "organizo",
               lambda: self.cambiar("organizo")).pack(side="left")
        avisos = sorted(me_uni if pestana == "me_uni" else organizo, key=inicio_de)
        if not avisos:
            if pestana == "me_uni":
                vacio(self.c, "Todavía no te sumas a nada", "Mira los avisos abiertos: cuando te sumes a uno, aparece "
                                                            "aquí.", ("Ver los avisos", self.ir(4)))
            else:
                vacio(self.c, "No has publicado avisos", "Publica lo que te falta y aquí verás cómo se va llenando.",
                      ("Publicar un aviso", self.ir(6)))
            return
        lista(self.c, avisos, self.d, self.app.abrir_aviso, lambda a: self.nota(a, pestana))

    def nota(self, a, pestana) -> tuple[str, str]:
        if a["cancelado"]:
            return "Se canceló", "Quien lo publicó o la administración lo sacó de la lista."
        if libres(a) == 0:
            return "¡Grupo completo!", f"Ya están todos. {texto_cuando(a)} en {a['lugar']}."
        if not abierto(a):
            return "Se cerró", f"Llegaron {ocupados(a)} de {a['total']}."
        if pestana == "organizo":
            return (f"Buscando gente. {texto_falta_tiempo(cierre_de(a))}.",
                    f"Van {ocupados(a)} de {a['total']}. {texto_faltan(libres(a))}.")
        return f"Estás dentro. Todavía {texto_faltan(libres(a)).lower()}.", f"{texto_cuando(a)} en {a['lugar']}."

    def cambiar(self, pestana) -> None:
        self.estado["pestana"] = pestana
        self.rehacer()


class V09Clave(Ventana):
    nombre = "Administración"
    ancho = 460

    def construir(self) -> None:
        Enlace(self.c, "← Volver a los avisos", self.ir(4), chico=True).pack(anchor="w")
        titulo(self.c, "Administración", 1).pack(fill="x", pady=(10, 0))
        suave(self.c, "Solo para quien administra Join In. Escribe la clave de administración.").pack(
            fill="x", pady=(4, 18))
        rotulo(self.c, "Clave")
        self.campo = Campo(self.c, "Clave de administración", oculto=True, al_enter=self.entrar)
        self.campo.pack(fill="x")
        self.error = error(self.c)
        self.error.pack(fill="x", pady=(6, 0))
        Boton(self.c, "Entrar", self.entrar).pack(fill="x", pady=(8, 0))

    def entrar(self) -> None:
        if self.d.intentos_clave >= INTENTOS_CLAVE:
            self.error.configure(text="Demasiados intentos. Cierra Join In y vuelve a abrirlo para probar de nuevo.")
            return
        if not self.campo.valor:
            self.error.configure(text="Escribe la clave.")
            return
        if self.campo.valor != CLAVE_ADMIN:
            self.d.intentos_clave += 1
            quedan = INTENTOS_CLAVE - self.d.intentos_clave
            self.campo.poner("")
            self.error.configure(text="Clave incorrecta. " + (
                "Te queda 1 intento." if quedan == 1 else f"Te quedan {quedan} intentos." if quedan
                else "No quedan intentos."))
            return
        self.d.intentos_clave = 0
        self.d.es_admin = True
        self.app.mostrar(10)
        self.app.avisar("Entraste a la administración.")


class V10Admin(Ventana):
    nombre = "Panel de administración"
    ancho = 900

    def construir(self) -> None:
        self.seccion_admin = self.estado.setdefault("seccion", "Resumen")
        cabeza = tk.Frame(self.c, bg=PAPEL)
        cabeza.pack(fill="x")
        tk.Label(cabeza, text="Administración", font=L.h1, fg=TINTA, bg=PAPEL).pack(side="left")
        Enlace(cabeza, "Salir de la administración", self.salir, chico=True, color=GRIS).pack(side="right",
                                                                                            pady=(12, 0))
        menu = tk.Frame(self.c, bg=PAPEL)
        menu.pack(fill="x", pady=(14, 6))
        pendientes = len(self.con_denuncias())
        for nombre in ("Resumen", "Denuncias", "Palabras del filtro", "Bloqueados", "Todos los avisos",
                       "Correos en uso"):
            texto = f"Denuncias ({pendientes})" if nombre == "Denuncias" and pendientes else nombre
            opcion(menu, texto, nombre == self.seccion_admin, lambda n=nombre: self.ir_a(n)).pack(side="left",
                                                                                                  padx=(0, 6))
        separador(self.c).pack(fill="x", pady=(8, 0))
        self.z = tk.Frame(self.c, bg=PAPEL)
        self.z.pack(fill="x", pady=(18, 0))
        {"Resumen": self.resumen, "Denuncias": self.denuncias, "Palabras del filtro": self.palabras,
         "Bloqueados": self.bloqueados, "Todos los avisos": self.todos, "Correos en uso": self.correos}[
            self.seccion_admin]()

    def con_denuncias(self) -> list[dict]:
        return [a for a in self.d.avisos if a["denuncias"] and not a["cancelado"]]

    def ir_a(self, nombre) -> None:
        self.estado["seccion"] = nombre
        self.rehacer()

    def salir(self) -> None:
        self.d.es_admin = False
        self.app.mostrar(4)
        self.app.avisar("Saliste de la administración.")

    def resumen(self) -> None:
        semana = datetime.now() - timedelta(days=7)
        cifras = [
            (sum(abierto(a) for a in self.d.avisos), "avisos abiertos ahora"),
            (sum(a["creado"] >= semana for a in self.d.avisos), "avisos publicados en 7 días"),
            (sum(len(a["inscritos"]) for a in self.d.avisos), "veces que alguien se sumó"),
            (len(self.con_denuncias()), "avisos con denuncias por revisar"),
            (len(self.d.bloqueados), "textos frenados por el filtro"),
            (sum(a["cancelado"] for a in self.d.avisos), "avisos cancelados"),
            (len(self.d.correos), "estudiantes con cuenta"),
            (sum(len(a["comentarios"]) for a in self.d.avisos), "comentarios"),
            (len(PALABRAS_BASE) + len(self.d.reglas), "palabras en el filtro"),
        ]
        grilla = tk.Frame(self.z, bg=PAPEL)
        grilla.pack(fill="x")
        for i, (n, texto) in enumerate(cifras):
            cuadro = caja(grilla)
            cuadro.grid(row=i // 3, column=i % 3, sticky="nsew", padx=(0 if i % 3 == 0 else 6, 0), pady=(0, 6))
            tk.Label(cuadro, text=str(n), font=L.cifra, fg=TINTA, bg=SUAVE, anchor="w").pack(fill="x")
            tk.Label(cuadro, text=texto, font=L.chico, fg=GRIS, bg=SUAVE, anchor="w").pack(fill="x")
        for col in range(3):
            grilla.columnconfigure(col, weight=1, uniform="cifras")
        titulo(self.z, "Sesiones de administración", 3).pack(fill="x", pady=(24, 0))
        suave(self.z, "Si alguien más pudo ver la clave, cierra todas las sesiones de administración.", True).pack(
            fill="x", pady=(2, 10))
        Boton(self.z, "Cerrar todas las sesiones de administración", self.cerrar_sesiones, "peligro").pack(anchor="w")

    def cerrar_sesiones(self) -> None:
        if self.app.confirmar("Cerrar sesiones", "Se cierran todas las sesiones de administración, también la tuya."
                                                 "\n\n¿Seguir?"):
            self.salir()

    def denuncias(self) -> None:
        avisos = self.con_denuncias()
        if not avisos:
            vacio(self.z, "No hay denuncias por revisar", f"Cuando alguien denuncie un aviso, aparece aquí. Con "
                                                          f"{MAX_DENUNCIAS} denuncias, el aviso sale solo de la lista.")
            return
        for a in avisos:
            lista(self.z, [a], self.d, self.app.abrir_aviso)
            cuadro = caja(self.z, ROJO_SUAVE)
            cuadro.pack(fill="x")
            n = len(a["denuncias"])
            tk.Label(cuadro, text="1 denuncia" if n == 1 else f"{n} denuncias", font=L.chico_negrita, fg=ROJO,
                     bg=ROJO_SUAVE, anchor="w").pack(fill="x", pady=(0, 2))
            for d in a["denuncias"]:
                texto = f"{d['motivo']}, {texto_hace(d['momento'])}" + (
                    f": «{d['comentario']}»" if d["comentario"] else "")
                tk.Label(cuadro, text=texto, font=L.chico, fg=TINTA, bg=ROJO_SUAVE, anchor="w").pack(fill="x")
            botones = tk.Frame(self.z, bg=PAPEL)
            botones.pack(fill="x", pady=(8, 22))
            Boton(botones, "Está bien, descartar denuncias", lambda a=a: self.descartar(a), "secundario").pack(
                side="left")
            Boton(botones, "Sacar de la lista", lambda a=a: self.sacar(a), "peligro").pack(side="left", padx=(10, 0))

    def descartar(self, a) -> None:
        a["denuncias"] = []
        self.app.avisar("Descartaste las denuncias. El aviso sigue en la lista.")
        self.rehacer()

    def sacar(self, a) -> None:
        if self.app.confirmar("Sacar de la lista", f"«{a['titulo']}» sale de la lista y a quienes se sumaron les "
                                                   "aparecerá como cancelado.\n\n¿Sacarlo?"):
            a["cancelado"] = True
            self.app.avisar("El aviso salió de la lista.")
            self.rehacer()

    def palabras(self) -> None:
        Parrafo(self.z, f"El filtro trae {len(PALABRAS_BASE)} palabras de fábrica. Las que agregues aquí también se "
                        "bloquean en títulos, lugares, detalles, comentarios y nombres.", color=GRIS).pack(fill="x")
        titulo(self.z, "Agregar una palabra", 3).pack(fill="x", pady=(20, 8))
        formulario = tk.Frame(self.z, bg=PAPEL)
        formulario.pack(fill="x")
        self.campos = []
        for i, (texto, ayuda) in enumerate((("Palabra o frase", "Ej: pico"),
                                            ("Solo si aparece cerca de (opcional)", "Ej: chupa, mi, tu"),
                                            ("Menos en (opcional)", "Ej: hora pico, y pico"))):
            col = tk.Frame(formulario, bg=PAPEL)
            col.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0))
            rotulo(col, texto)
            campo = Campo(col, ayuda, al_enter=self.agregar, largo=60 if i == 0 else 200)
            campo.pack(fill="x")
            self.campos.append(campo)
            formulario.columnconfigure(i, weight=1, uniform="regla")
        suave(self.z, "Separa con comas. Si dejas vacío «cerca de», la palabra se bloquea siempre.", True).pack(
            fill="x", pady=(6, 0))
        self.error_regla = error(self.z)
        self.error_regla.pack(fill="x", pady=(4, 0))
        Boton(self.z, "Agregar a la lista", self.agregar).pack(anchor="w", pady=(6, 0))

        titulo(self.z, f"Palabras agregadas ({len(self.d.reglas)})", 3).pack(fill="x", pady=(26, 6))
        separador(self.z).pack(fill="x")
        if not self.d.reglas:
            suave(self.z, "Todavía no agregas palabras. Las que agregues aparecen aquí y puedes quitarlas cuando "
                          "quieras.").pack(fill="x", pady=(10, 0))
        for regla in self.d.reglas:
            fila = tk.Frame(self.z, bg=PAPEL, pady=8)
            fila.pack(fill="x")
            texto = tk.Frame(fila, bg=PAPEL)
            texto.pack(side="left", fill="x", expand=True)
            tk.Label(texto, text=regla["palabra"], font=L.negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(fill="x")
            detalle = "Se bloquea siempre" if not regla["cerca"] else "Solo cerca de: " + ", ".join(regla["cerca"])
            if regla["excepto"]:
                detalle += ". Menos en: " + ", ".join(regla["excepto"])
            tk.Label(texto, text=detalle + ".", font=L.chico, fg=GRIS, bg=PAPEL, anchor="w").pack(fill="x")
            Boton(fila, "Quitar", lambda r=regla: self.quitar(r), "peligro", alto=30).pack(side="right")
            separador(self.z).pack(fill="x")

        titulo(self.z, "Probar el filtro", 3).pack(fill="x", pady=(26, 8))
        fila = tk.Frame(self.z, bg=PAPEL)
        fila.pack(fill="x")
        Boton(fila, "Probar", self.probar, "secundario", alto=40).pack(side="right", padx=(10, 0))
        self.prueba = Campo(fila, "Escribe un texto como lo escribiría alguien", al_enter=self.probar)
        self.prueba.pack(side="left", fill="x", expand=True)
        self.resultado = Parrafo(self.z, "", L.chico)
        self.resultado.pack(fill="x", pady=(6, 0))
        tk.Label(self.z, text="De fábrica: " + ", ".join(PALABRAS_BASE), font=L.chico, fg=GRIS, bg=PAPEL,
                 anchor="w", justify="left", wraplength=860).pack(fill="x", pady=(22, 0))

    def agregar(self) -> None:
        palabra = " ".join(palabras_de(self.campos[0].valor))
        if not palabra:
            self.error_regla.configure(text="Escribe la palabra o frase que quieres bloquear.")
            return
        if palabra in PALABRAS_BASE or any(r["palabra"] == palabra for r in self.d.reglas):
            self.error_regla.configure(text=f"«{palabra}» ya está en el filtro.")
            return
        self.d.reglas.append({"palabra": palabra, "cerca": lista_de_comas(self.campos[1].valor),
                              "excepto": lista_de_comas(self.campos[2].valor)})
        self.app.avisar(f"Agregaste «{palabra}» al filtro.")
        self.rehacer()

    def quitar(self, regla) -> None:
        self.d.reglas.remove(regla)
        self.app.avisar(f"Quitaste «{regla['palabra']}» del filtro.")
        self.rehacer()

    def probar(self) -> None:
        texto = self.prueba.valor.strip()
        if not texto:
            self.resultado.configure(text="Escribe un texto para probar.", fg=GRIS)
            return
        malas = self.d.inapropiadas(texto)
        if malas:
            self.resultado.configure(text="Se bloquearía por: " + ", ".join(f"«{m}»" for m in malas) + ".", fg=ROJO)
        else:
            self.resultado.configure(text="Pasa: no tiene nada que el filtro bloquee.", fg=VERDE)

    def bloqueados(self) -> None:
        cabeza = tk.Frame(self.z, bg=PAPEL)
        cabeza.pack(fill="x")
        suave(cabeza, "Lo que el filtro no dejó publicar, con quién lo intentó.").pack(side="left", fill="x",
                                                                                       expand=True)
        if not self.d.bloqueados:
            vacio(self.z, "Nada bloqueado", "Cuando el filtro frene un título, un lugar, un nombre o un comentario, "
                                            "aparece aquí.")
            return
        Boton(cabeza, "Borrar el registro", self.borrar_bloqueados, "peligro", alto=32).pack(side="right")
        separador(self.z).pack(fill="x", pady=(12, 0))
        for b in self.d.bloqueados:
            fila = tk.Frame(self.z, bg=PAPEL, pady=8)
            fila.pack(fill="x")
            arriba = tk.Frame(fila, bg=PAPEL)
            arriba.pack(fill="x")
            tk.Label(arriba, text=f"{b['campo']} de {b['quien']}", font=L.chico_negrita, fg=TINTA, bg=PAPEL).pack(
                side="left")
            tk.Label(arriba, text=texto_hace(b["momento"]), font=L.chico, fg=GRIS, bg=PAPEL).pack(side="left",
                                                                                               padx=(8, 0))
            for palabra in b["palabras"]:
                etiqueta(arriba, palabra, ROJO, ROJO_SUAVE).pack(side="right", padx=(4, 0))
            Parrafo(fila, b["texto"]).pack(fill="x", pady=(2, 0))
            separador(self.z).pack(fill="x")

    def borrar_bloqueados(self) -> None:
        if self.app.confirmar("Borrar el registro", "¿Borrar todo el registro de textos bloqueados?"):
            self.d.bloqueados.clear()
            self.app.avisar("Borraste el registro.")
            self.rehacer()

    def todos(self) -> None:
        def estado(a):
            if a["cancelado"]:
                return "Cancelados"
            if abierto(a):
                return "Abiertos"
            return "Completos" if libres(a) == 0 else "Cerrados"

        filtro = self.estado.setdefault("filtro", "Todos")
        cabeza = tk.Frame(self.z, bg=PAPEL)
        cabeza.pack(fill="x")
        filtros = tk.Frame(cabeza, bg=PAPEL)
        filtros.pack(side="left")
        for nombre in ("Todos", "Abiertos", "Completos", "Cerrados", "Cancelados"):
            n = len(self.d.avisos) if nombre == "Todos" else sum(estado(a) == nombre for a in self.d.avisos)
            opcion(filtros, f"{nombre} ({n})", nombre == filtro, lambda k=nombre: self.filtrar(k)).pack(
                side="left", padx=(0, 6))
        if self.d.avisos:
            Boton(cabeza, "Borrar todos", self.borrar_todos, "peligro", alto=32).pack(side="right")
        visibles = [a for a in self.d.avisos if filtro == "Todos" or estado(a) == filtro]
        tk.Frame(self.z, height=14, bg=PAPEL).pack()
        if not visibles:
            vacio(self.z, "No hay avisos aquí", "Prueba con otro filtro." if self.d.avisos
                  else "Cuando alguien publique, aparece aquí.")
            return
        for a in sorted(visibles, key=lambda x: x["creado"], reverse=True):
            lista(self.z, [a], self.d, self.app.abrir_aviso)
            botones = tk.Frame(self.z, bg=PAPEL)
            botones.pack(fill="x", pady=(0, 16))
            if not a["cancelado"]:
                Enlace(botones, "Sacar de la lista", lambda a=a: self.sacar(a), chico=True, color=ROJO).pack(
                    side="left", padx=(0, 16))
            Enlace(botones, "Borrar para siempre", lambda a=a: self.borrar(a), chico=True, color=ROJO).pack(
                side="left")

    def filtrar(self, nombre) -> None:
        self.estado["filtro"] = nombre
        self.rehacer()

    def borrar(self, a) -> None:
        if self.app.confirmar("Borrar para siempre", f"Se borra «{a['titulo']}» con sus inscritos y comentarios. "
                                                     "No se puede deshacer.\n\n¿Borrarlo?"):
            self.d.avisos.remove(a)
            self.app.avisar("Aviso borrado para siempre.")
            self.rehacer()

    def borrar_todos(self) -> None:
        texto = simpledialog.askstring("Borrar todos los avisos", "Se borran TODOS los avisos con sus inscritos y "
                                       "comentarios. No se puede deshacer.\n\nPara confirmar, escribe BORRAR:",
                                       parent=self.app.raiz)
        if texto is None:
            return
        if texto.strip() != "BORRAR":
            self.app.avisar("No se borró nada: había que escribir BORRAR.", True)
            return
        cuantos = len(self.d.avisos)
        self.d.avisos.clear()
        self.app.avisar("Se borró 1 aviso." if cuantos == 1 else f"Se borraron {cuantos} avisos.")
        self.rehacer()

    def correos(self) -> None:
        Parrafo(self.z, "Cada correo queda unido a un solo computador. Si alguien cambió de computador, libera su "
                        "correo para que pueda entrar de nuevo con un código.", color=GRIS).pack(fill="x")
        if not self.d.correos:
            vacio(self.z, "No hay correos en uso", "Todavía no entra nadie.")
            return
        separador(self.z).pack(fill="x", pady=(14, 0))
        for persona in sorted(self.d.correos, key=lambda p: p["usado"], reverse=True):
            fila = tk.Frame(self.z, bg=PAPEL, pady=8)
            fila.pack(fill="x")
            texto = tk.Frame(fila, bg=PAPEL)
            texto.pack(side="left", fill="x", expand=True)
            tu = " (tú)" if self.d.usuario and persona["correo"] == self.d.usuario["correo"] else ""
            tk.Label(texto, text=persona["nombre"] + tu, font=L.negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(fill="x")
            tk.Label(texto, text=f"{persona['correo']}   Último uso: {texto_hace(persona['usado'])}", font=L.chico,
                     fg=GRIS, bg=PAPEL, anchor="w").pack(fill="x")
            Boton(fila, "Liberar", lambda p=persona: self.liberar(p), "secundario", alto=32).pack(side="right")
            separador(self.z).pack(fill="x")

    def liberar(self, persona) -> None:
        if not self.app.confirmar("Liberar correo", f"Se cierra la sesión de {persona['correo']} y podrá entrar de "
                                                    "nuevo con un código desde otro computador.\n\n¿Liberarlo?"):
            return
        self.d.correos.remove(persona)
        if self.d.usuario and self.d.usuario["correo"] == persona["correo"]:
            self.d.usuario = None
            self.d.es_admin = False
            self.app.estados.clear()
            self.app.mostrar(1)
            self.app.avisar("Liberaste tu propio correo: entra de nuevo con un código.")
            return
        self.app.avisar(f"Liberaste {persona['correo']}.")
        self.rehacer()


VENTANAS = [V01Ingreso, V02Codigo, V03Nombre, V04Avisos, V05Aviso, V06Publicar, V07Publicado, V08Buzon, V09Clave,
            V10Admin]


def main() -> None:
    global L
    registrar_letras()
    raiz = tk.Tk(className="JoinIn")
    ancho = min(1060, int(raiz.winfo_screenwidth() * 0.92))
    alto = min(760, int(raiz.winfo_screenheight() * 0.86))
    raiz.geometry(f"{ancho}x{alto}")
    raiz.minsize(min(860, ancho), min(560, alto))
    L = preparar_letras(raiz)
    app = JoinIn(raiz)
    inicial = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1
    inicial = max(1, min(inicial, len(VENTANAS)))
    if inicial > 3:
        app.datos.usuario = {"nombre": "Nicolás Pérez", "correo": f"nicolas.perez@{DOMINIO}"}
        app.datos.es_admin = inicial == 10
    elif inicial > 1:
        app.datos.correo_pendiente = f"{'nicolas.perez' if inicial == 2 else 'tomas.diaz'}@{DOMINIO}"
        app.datos.codigo = nuevo_codigo()
    app.mostrar(inicial)
    raiz.mainloop()


if __name__ == "__main__":
    main()
