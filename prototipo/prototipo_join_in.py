"""
Prototipo de Join In: 10 ventanas del programa, navegables y sin conexión.

Es un archivo aparte del programa real (carpeta escritorio/). Se ve igual,
pero no habla con ningún servidor: los botones llevan de una ventana a otra
y los que harían algo de verdad (sumarse, publicar, comentar) solo muestran
un aviso abajo. Los datos son de ejemplo.

Las 10 ventanas:
   1. Ingreso con el correo de la U
   2. Código que llega por correo
   3. Nombre (la primera vez)
   4. Avisos (la ventana principal)
   5. Detalle de un aviso
   6. Publicar un aviso
   7. Aviso publicado
   8. Mi buzón
   9. Clave de administración
  10. Panel de administración

Para abrirlo:   python prototipo_join_in.py
Solo usa Tkinter (viene con Python). Abajo hay una barra para saltar de una
ventana a otra en orden, útil para mostrarlo.
"""

from __future__ import annotations

import ctypes
import sys
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import ttk

# --------------------------------------------------------------------------- colores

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

COLORES = {"Fútbol": "#1F7A4C", "Estudio": "#1D4FA8", "Juegos de mesa": "#5B33B8", "Básquetbol": "#C2520A",
           "Salida / Panorama": "#B3225F", "Vóleibol": "#0B6E80", "Tenis / Pádel": "#6B7A12",
           "Videojuegos": "#3B45B5", "Otro": "#56645C"}

# --------------------------------------------------------------------------- datos de ejemplo

AVISOS = [
    {"titulo": "Pichanga 7 vs 7, nos falta uno", "categoria": "Fútbol", "dia": "Hoy", "hora": "20:30",
     "lugar": "Cancha sintética Campus Chuyaca", "organiza": "Camila Rojas", "costo": "$1.500 por persona",
     "van": 6, "total": 7, "dentro": True,
     "detalles": "Se paga la cancha entre todos. Traer polera oscura y canilleras."},
    {"titulo": "Catan y Dixit en la sala de estudiantes", "categoria": "Juegos de mesa", "dia": "Hoy",
     "hora": "18:00", "lugar": "Sala de estudiantes, edificio B", "organiza": "Fernanda Vera", "costo": "Gratis",
     "van": 3, "total": 6, "dentro": False, "detalles": ""},
    {"titulo": "Junta de estudio: Cálculo II", "categoria": "Estudio", "dia": "Mañana", "hora": "16:00",
     "lugar": "Biblioteca Campus Chuyaca, sala 3", "organiza": "Matías Soto", "costo": "Gratis",
     "van": 3, "total": 5, "dentro": True, "detalles": "Repasamos integrales para el certamen del viernes."},
    {"titulo": "3 vs 3 en el gimnasio", "categoria": "Básquetbol", "dia": "Mañana", "hora": "19:00",
     "lugar": "Gimnasio universitario", "organiza": "Diego Muñoz", "costo": "Gratis", "van": 4, "total": 6,
     "dentro": False, "detalles": ""},
    {"titulo": "Salida al Volcán Osorno", "categoria": "Salida / Panorama", "dia": "sáb 12", "hora": "08:00",
     "lugar": "Terminal de buses Osorno", "organiza": "Javiera Castro", "costo": "$5.000 por persona",
     "van": 3, "total": 8, "dentro": False,
     "detalles": "Vamos en bus y subimos hasta el refugio. Llevar almuerzo y ropa de agua."},
]
MIO = {"titulo": "Vóleibol en la playa de Maicolpué", "categoria": "Vóleibol", "dia": "sáb 12", "hora": "15:00",
       "lugar": "Playa Maicolpué", "organiza": "Nicolás Pérez", "costo": "Gratis", "van": 3, "total": 8,
       "dentro": False, "mio": True, "detalles": ""}

# --------------------------------------------------------------------------- letras

L = None  # se arman al abrir la ventana


def registrar_letras() -> None:
    """Si está la carpeta del programa real al lado, usa su letra de títulos (Literata)."""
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
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure("TCombobox", padding=(9, 7), fieldbackground=BLANCO, bordercolor="#C5CCC2", arrowcolor=GRIS)
    estilo.configure("Vertical.TScrollbar", background="#D3D8D0", troughcolor=PAPEL, bordercolor=PAPEL,
                     arrowcolor=GRIS, gripcount=0)
    return letras


# --------------------------------------------------------------------------- piezas


def fondo(widget) -> str:
    try:
        return widget.cget("bg")
    except tk.TclError:
        return PAPEL


def redondeado(lienzo, x1, y1, x2, y2, r, **opciones):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    puntos = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2,
              x1, y2 - r, x1, y1 + r, x1, y1]
    return lienzo.create_polygon(puntos, smooth=True, **opciones)


ESTILOS = {
    "principal": (VERDE, BLANCO, VERDE, VERDE_OSCURO),
    "secundario": (BLANCO, TINTA, "#C5CCC2", SUAVE),
    "peligro": (BLANCO, ROJO, "#E2B5AB", ROJO_SUAVE),
    "destacado": (AMARILLO, TINTA, TINTA, "#F5C400"),
    "pastilla": (BLANCO, TINTA, LINEA, SUAVE),
    "pastilla_activa": (VERDE, BLANCO, VERDE, VERDE_OSCURO),
}


class Boton(tk.Canvas):
    """Botón con esquinas redondeadas, dibujado en un Canvas."""

    def __init__(self, padre, texto, comando=None, estilo="principal", alto=38, radio=8, letra=None, ancho=None):
        self.letra = letra or L.boton
        self.texto, self.comando, self.estilo, self.radio = texto, comando, estilo, radio
        self.encima = False
        super().__init__(padre, width=ancho or self.letra.measure(texto) + 34, height=alto, bg=fondo(padre),
                         highlightthickness=0, bd=0, cursor="hand2")
        self.bind("<Enter>", lambda ev: self._encima(True))
        self.bind("<Leave>", lambda ev: self._encima(False))
        self.bind("<ButtonRelease-1>", lambda ev: self.comando and self.comando())
        self.bind("<Configure>", lambda ev: self._dibujar())
        self._dibujar()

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
        self.bind("<Button-1>", lambda ev: comando and comando())


class Parrafo(tk.Label):
    def __init__(self, padre, texto="", letra=None, color=TINTA):
        super().__init__(padre, text=texto, font=letra or L.texto, fg=color, bg=fondo(padre), justify="left",
                         anchor="w")
        self.bind("<Configure>", lambda ev: self.configure(wraplength=max(ev.width - 2, 50)))


def titulo(padre, texto, nivel=1, color=TINTA) -> Parrafo:
    return Parrafo(padre, texto, {0: L.portada, 1: L.h1, 2: L.h2, 3: L.h3}[nivel], color)


def suave(padre, texto, chico=False) -> Parrafo:
    return Parrafo(padre, texto, L.chico if chico else L.texto, GRIS)


def rotulo(padre, texto) -> None:
    tk.Label(padre, text=texto, font=L.chico_negrita, fg=TINTA, bg=fondo(padre), anchor="w").pack(fill="x",
                                                                                                    pady=(0, 5))


def marcado(padre, texto) -> tk.Label:
    return tk.Label(padre, text=texto, bg=RESALTE, fg=TINTA, padx=5, pady=1, font=L.negrita)


def etiqueta(padre, texto, color=VERDE, relleno=VERDE_SUAVE) -> tk.Label:
    return tk.Label(padre, text=texto, bg=relleno, fg=color, padx=7, pady=1, font=L.chico_negrita)


def separador(padre) -> tk.Frame:
    return tk.Frame(padre, height=1, bg=LINEA)


class Campo(tk.Frame):
    """Un campo de texto con borde. En el prototipo lo que se escribe no se envía a ningún lado."""

    def __init__(self, padre, ayuda="", oculto=False, ancho=20):
        super().__init__(padre, bg=BLANCO, highlightthickness=1, highlightbackground="#C5CCC2",
                         highlightcolor="#C5CCC2")
        self.ayuda, self.oculto = ayuda, oculto
        self.entrada = tk.Entry(self, relief="flat", bd=0, bg=BLANCO, fg="#8A938C", font=L.texto, width=ancho,
                                insertbackground=TINTA, highlightthickness=0)
        self.entrada.pack(fill="x", padx=10, ipady=7)
        self.entrada.insert(0, ayuda)
        self.entrada.bind("<FocusIn>", self._entrar)
        self.entrada.bind("<FocusOut>", self._salir)

    def _entrar(self, evento=None) -> None:
        self.configure(highlightbackground=VERDE, highlightcolor=VERDE, highlightthickness=2)
        if self.entrada.get() == self.ayuda and self.entrada.cget("fg") == "#8A938C":
            self.entrada.delete(0, "end")
            self.entrada.configure(fg=TINTA, show="•" if self.oculto else "")

    def _salir(self, evento=None) -> None:
        self.configure(highlightbackground="#C5CCC2", highlightcolor="#C5CCC2", highlightthickness=1)
        if not self.entrada.get():
            self.entrada.configure(fg="#8A938C", show="")
            self.entrada.insert(0, self.ayuda)


def area_texto(padre, lineas=3) -> tk.Frame:
    marco = tk.Frame(padre, bg=BLANCO, highlightthickness=1, highlightbackground="#C5CCC2", highlightcolor=VERDE)
    tk.Text(marco, height=lineas, relief="flat", bd=0, bg=BLANCO, fg=TINTA, font=L.texto, padx=10, pady=8,
            width=20, wrap="word", highlightthickness=0).pack(fill="both", expand=True)
    return marco


class Pagina(tk.Frame):
    """El contenido que se desplaza: una columna centrada, como una página."""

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
        self.bind_all("<MouseWheel>", lambda ev: self.lienzo.yview_scroll(-int(ev.delta / 120) * 3, "units"))
        self.bind_all("<Button-4>", lambda ev: self.lienzo.yview_scroll(-3, "units"))
        self.bind_all("<Button-5>", lambda ev: self.lienzo.yview_scroll(3, "units"))

    def _ajustar(self, evento) -> None:
        ancho = max(min(evento.width - 56, self.ancho_max), 300)
        self.lienzo.coords(self.ventana, (evento.width - ancho) // 2, 26)
        self.lienzo.itemconfigure(self.ventana, width=ancho)


def ficha(padre, tam=30) -> tk.Canvas:
    """La ficha amarilla con «+1», el logo de Join In."""
    lienzo = tk.Canvas(padre, width=tam, height=tam, bg=fondo(padre), highlightthickness=0, bd=0)
    borde = max(2, round(tam / 16))
    redondeado(lienzo, borde / 2, borde / 2, tam - borde / 2, tam - borde / 2, tam * 0.28, fill=AMARILLO,
               outline=TINTA, width=borde)
    lienzo.create_text(tam / 2, tam / 2 + 1, text="+1", fill=TINTA, font=(L.serif, max(9, round(tam * 0.32)), "bold"))
    return lienzo


def puntos(padre, van, total, tam=9) -> tk.Canvas:
    """Un puntito por persona: verdes los que van, amarillos los que faltan."""
    lienzo = tk.Canvas(padre, width=total * (tam + 4), height=tam + 2, bg=fondo(padre), highlightthickness=0, bd=0)
    for i in range(total):
        x = i * (tam + 4) + 1
        lleno = i < van
        lienzo.create_oval(x, 1, x + tam, tam + 1, fill=VERDE if lleno else RESALTE,
                           outline=VERDE if lleno else "#C9A600")
    return lienzo


def fila_aviso(padre, aviso, al_abrir=None, nota=None) -> tk.Frame:
    """Un aviso de la lista: día y hora, título y lugar, y cuántos faltan."""
    fila = tk.Frame(padre, bg=PAPEL, cursor="hand2" if al_abrir else "")
    cuando = tk.Frame(fila, bg=PAPEL, width=78)
    cuando.pack(side="left", fill="y", padx=(4, 12), pady=14)
    cuando.pack_propagate(False)
    tk.Label(cuando, text=aviso["dia"], font=L.negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(fill="x")
    tk.Label(cuando, text=aviso["hora"], font=L.h3, fg=GRIS, bg=PAPEL, anchor="w").pack(fill="x")
    derecha = tk.Frame(fila, bg=PAPEL)
    derecha.pack(side="right", anchor="n", padx=(12, 4), pady=14)
    faltan = aviso["total"] - aviso["van"]
    marcado(derecha, "Falta 1" if faltan == 1 else f"Faltan {faltan}").pack(anchor="e")
    puntos(derecha, aviso["van"], aviso["total"]).pack(anchor="e", pady=(7, 3))
    tk.Label(derecha, text=f"{aviso['van']} de {aviso['total']}", font=L.chico, fg=GRIS, bg=PAPEL).pack(anchor="e")
    medio = tk.Frame(fila, bg=PAPEL)
    medio.pack(side="left", fill="both", expand=True, pady=12)
    Parrafo(medio, aviso["titulo"], L.h3).pack(fill="x")
    linea = tk.Frame(medio, bg=PAPEL)
    linea.pack(fill="x", pady=(3, 0))
    tk.Frame(linea, width=9, height=9, bg=COLORES[aviso["categoria"]]).pack(side="left", padx=(0, 6), pady=(2, 0))
    tk.Label(linea, text=aviso["categoria"], font=L.chico_negrita, fg=COLORES[aviso["categoria"]], bg=PAPEL).pack(
        side="left")
    tk.Label(linea, text=aviso["lugar"], font=L.chico, fg=GRIS, bg=PAPEL).pack(side="left", padx=(10, 0))
    pie = tk.Frame(medio, bg=PAPEL)
    pie.pack(fill="x", pady=(4, 0))
    tk.Label(pie, text=f"Organiza {aviso['organiza']}.  {aviso['costo']}", font=L.chico, fg=GRIS, bg=PAPEL).pack(
        side="left")
    if aviso.get("mio"):
        etiqueta(pie, "Tu aviso", TINTA, AMARILLO).pack(side="left", padx=(8, 0))
    elif aviso.get("dentro"):
        etiqueta(pie, "Ya estás dentro").pack(side="left", padx=(8, 0))
    if nota:
        caja = tk.Frame(medio, bg=SUAVE, padx=10, pady=6)
        caja.pack(fill="x", pady=(8, 0))
        tk.Label(caja, text=nota[0], font=L.chico_negrita, fg=TINTA, bg=SUAVE, anchor="w").pack(fill="x")
        tk.Label(caja, text=nota[1], font=L.chico, fg=GRIS, bg=SUAVE, anchor="w").pack(fill="x")
    if al_abrir:
        def enlazar(w):
            w.bind("<Button-1>", lambda ev: al_abrir(aviso), add="+")
            for hijo in w.winfo_children():
                enlazar(hijo)

        enlazar(fila)
    return fila


def lista(padre, avisos, al_abrir=None, notas=None) -> None:
    separador(padre).pack(fill="x")
    for aviso in avisos:
        fila_aviso(padre, aviso, al_abrir, notas(aviso) if notas else None).pack(fill="x")
        separador(padre).pack(fill="x")


# --------------------------------------------------------------------------- el prototipo


class Prototipo:
    """La ventana del prototipo: barra de arriba, la ventana que toca y una barra abajo para saltar."""

    def __init__(self, raiz: tk.Tk):
        self.raiz = raiz
        self.actual = None
        self.numero = 1
        self.toques: list[float] = []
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
            caja = tk.Frame(nav, bg=PAPEL)
            caja.pack(side="left", padx=(0, 22))
            etiqueta_nav = tk.Label(caja, text=texto, font=L.texto, fg=TINTA, bg=PAPEL, cursor="hand2")
            etiqueta_nav.pack()
            raya = tk.Frame(caja, height=2, bg=PAPEL)
            raya.pack(fill="x", pady=(3, 0))
            etiqueta_nav.bind("<Button-1>", lambda ev, n=numero: self.mostrar(n))
            self.secciones[numero] = (etiqueta_nav, raya)
        cuenta = tk.Label(fila, text="Nicolás  ▾", font=L.texto, fg=TINTA, bg=PAPEL, cursor="hand2", padx=6)
        cuenta.pack(side="right")
        cuenta.bind("<Button-1>", lambda ev: self._menu(cuenta))
        Boton(fila, "+  Publicar un aviso", lambda: self.mostrar(6)).pack(side="right", padx=(0, 18))
        separador(self.encabezado).pack(fill="x")

        self.zona = tk.Frame(raiz, bg=PAPEL)
        self.zona.pack(fill="both", expand=True)

        self.barra = tk.Frame(raiz, bg=SUAVE, padx=24, pady=7)
        self.barra.pack(side="bottom", fill="x")
        self.texto_barra = tk.Label(self.barra, text="", font=L.chico, fg=GRIS, bg=SUAVE)
        self.texto_barra.pack(side="left")
        Enlace(self.barra, "Siguiente ventana", lambda: self.mostrar(self.numero % len(VENTANAS) + 1), chico=True).pack(
            side="right")
        Enlace(self.barra, "Ventana anterior", lambda: self.mostrar((self.numero - 2) % len(VENTANAS) + 1),
               chico=True).pack(side="right", padx=(0, 16))
        self.aviso = tk.Label(raiz, text="", bg=TINTA, fg=BLANCO, font=L.texto, padx=16, pady=9)
        self._id_aviso = None

    def _menu(self, cuenta) -> None:
        menu = tk.Menu(self.raiz, tearoff=False, bg=PAPEL, fg=TINTA, activebackground=VERDE_SUAVE,
                       activeforeground=TINTA, font=L.texto)
        menu.add_command(label="Nicolás Pérez", state="disabled")
        menu.add_separator()
        menu.add_command(label="Mi buzón", command=lambda: self.mostrar(8))
        menu.add_command(label="Administración", command=lambda: self.mostrar(9))
        menu.add_separator()
        menu.add_command(label="Cerrar sesión", command=lambda: self.mostrar(1))
        try:
            menu.tk_popup(cuenta.winfo_rootx(), cuenta.winfo_rooty() + cuenta.winfo_height() + 4)
        finally:
            menu.grab_release()

    def mostrar(self, numero: int) -> None:
        """Abre la ventana número 1 a 10."""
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
        else:
            self.encabezado.pack_forget()
        self.actual = clase(self)
        self.actual.pack(fill="both", expand=True)
        self.texto_barra.configure(text=f"Prototipo sin conexión.  Ventana {numero} de {len(VENTANAS)}: "
                                        f"{clase.nombre}")
        self.raiz.title(f"Join In (prototipo): {clase.nombre}")

    def sin_conexion(self, que: str = "Este botón") -> None:
        """Lo que haría algo de verdad: en el prototipo, solo un aviso abajo."""
        self.aviso.configure(text=f"{que}: en el prototipo no se envía nada.")
        self.aviso.place(relx=0.5, rely=1.0, y=-48, anchor="s")
        self.aviso.lift()
        if self._id_aviso:
            self.raiz.after_cancel(self._id_aviso)
        self._id_aviso = self.raiz.after(3000, self.aviso.place_forget)


class Ventana(tk.Frame):
    nombre = ""
    con_encabezado = True
    seccion = 0
    ancho = 760

    def __init__(self, proto: Prototipo):
        super().__init__(proto.zona, bg=PAPEL)
        self.proto = proto
        self.pagina = Pagina(self, self.ancho)
        self.pagina.pack(fill="both", expand=True)
        self.c = self.pagina.cuerpo
        self.construir()

    def ir(self, numero: int):
        return lambda *args: self.proto.mostrar(numero)

    def nada(self, que: str):
        return lambda *args: self.proto.sin_conexion(que)

    def construir(self) -> None:
        pass


def portada(padre, texto) -> None:
    tk.Frame(padre, height=40, bg=PAPEL).pack()
    ficha(padre, 58).pack(anchor="w")
    titulo(padre, "Join In", 0).pack(fill="x", pady=(14, 0))
    Parrafo(padre, texto, color=GRIS).pack(fill="x", pady=(6, 0))


def caja_ingreso(padre) -> tk.Frame:
    caja = tk.Frame(padre, bg=PAPEL, highlightthickness=1, highlightbackground=LINEA, highlightcolor=LINEA,
                    padx=24, pady=20)
    caja.pack(fill="x", pady=(28, 0))
    return caja


class V01Ingreso(Ventana):
    nombre = "Ingreso con el correo de la U"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, "¿Les falta uno para la pichanga? ¿Buscas con quién repasar Cálculo? Publícalo y que se "
                        "sume quien quiera. Solo para estudiantes de la ULagos.")
        caja = caja_ingreso(self.c)
        titulo(caja, "Entra con tu correo de la U", 2).pack(fill="x")
        suave(caja, "Te mandamos un código de 6 números. No necesitas contraseña.").pack(fill="x", pady=(4, 14))
        rotulo(caja, "Correo institucional")
        Campo(caja, "nombre@alumnos.ulagos.cl").pack(fill="x")
        Boton(caja, "Enviarme el código", self.ir(2)).pack(fill="x", pady=(14, 0))
        suave(self.c, "Un correo, un computador: después de esta vez entras directo, sin código.", chico=True).pack(
            fill="x", pady=(12, 0))


class V02Codigo(Ventana):
    nombre = "Código que llega por correo"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, "¿Les falta uno para la pichanga? ¿Buscas con quién repasar Cálculo? Publícalo y que se "
                        "sume quien quiera. Solo para estudiantes de la ULagos.")
        caja = caja_ingreso(self.c)
        titulo(caja, "Revisa tu correo", 2).pack(fill="x")
        suave(caja, "Mandamos un código a nicolas.perez@alumnos.ulagos.cl. Vence en 10 minutos. Si no lo ves, "
                    "busca en la carpeta de spam.").pack(fill="x", pady=(4, 14))
        rotulo(caja, "Código")
        Campo(caja, "123456").pack(fill="x")
        Boton(caja, "Entrar", self.ir(3)).pack(fill="x", pady=(14, 0))
        otros = tk.Frame(caja, bg=PAPEL)
        otros.pack(fill="x", pady=(14, 0))
        Enlace(otros, "Cambiar el correo", self.ir(1), chico=True).pack(side="left")
        Enlace(otros, "Mandar otro código", self.nada("Mandar otro código"), chico=True).pack(side="left",
                                                                                              padx=(16, 0))


class V03Nombre(Ventana):
    nombre = "Nombre (la primera vez)"
    con_encabezado = False
    ancho = 460

    def construir(self) -> None:
        portada(self.c, "¿Les falta uno para la pichanga? ¿Buscas con quién repasar Cálculo? Publícalo y que se "
                        "sume quien quiera. Solo para estudiantes de la ULagos.")
        caja = caja_ingreso(self.c)
        titulo(caja, "¿Cómo te llamas?", 2).pack(fill="x")
        suave(caja, "Es el nombre que verán los demás cuando te sumes a algo o comentes. Tu correo no lo ve "
                    "nadie.").pack(fill="x", pady=(4, 14))
        rotulo(caja, "Nombre y apellido")
        Campo(caja, "Ej: Camila Rojas").pack(fill="x")
        Boton(caja, "Listo, entrar", self.ir(4)).pack(fill="x", pady=(14, 0))


class V04Avisos(Ventana):
    nombre = "Avisos (ventana principal)"
    seccion = 4

    def construir(self) -> None:
        self.categoria = None
        titulo(self.c, "Buenas tardes, Nicolás", 1).pack(fill="x")
        suave(self.c, f"Hay {len(AVISOS)} avisos abiertos. Haz clic en uno para ver de qué se trata y sumarte.").pack(
            fill="x", pady=(4, 0))
        self.filtros = tk.Frame(self.c, bg=PAPEL)
        self.filtros.pack(fill="x", pady=(18, 16))
        self.zona = tk.Frame(self.c, bg=PAPEL)
        self.zona.pack(fill="x")
        self.pintar()

    def pintar(self) -> None:
        for marco in (self.filtros, self.zona):
            for hijo in marco.winfo_children():
                hijo.destroy()
        categorias = [None] + list(dict.fromkeys(a["categoria"] for a in AVISOS))
        for cat in categorias:
            n = len(AVISOS) if cat is None else sum(a["categoria"] == cat for a in AVISOS)
            opcion(self.filtros, f"{cat or 'Todos'} ({n})", cat == self.categoria,
                   lambda k=cat: self.elegir(k)).pack(side="left", padx=(0, 6))
        lista(self.zona, [a for a in AVISOS if self.categoria in (None, a["categoria"])], self.ir(5))

    def elegir(self, categoria) -> None:
        self.categoria = categoria
        self.pintar()


class V05Aviso(Ventana):
    nombre = "Detalle de un aviso"
    seccion = 4

    def construir(self) -> None:
        a = AVISOS[0]
        Enlace(self.c, "← Volver", self.ir(4), chico=True).pack(anchor="w")
        linea = tk.Frame(self.c, bg=PAPEL)
        linea.pack(fill="x", pady=(14, 0))
        tk.Frame(linea, width=9, height=9, bg=COLORES[a["categoria"]]).pack(side="left", padx=(0, 6), pady=(2, 0))
        tk.Label(linea, text=a["categoria"], font=L.chico_negrita, fg=COLORES[a["categoria"]], bg=PAPEL).pack(
            side="left")
        titulo(self.c, a["titulo"], 1).pack(fill="x", pady=(6, 0))
        suave(self.c, f"Organiza {a['organiza']}. Publicado hace 2 h.").pack(fill="x", pady=(2, 0))
        caja = tk.Frame(self.c, bg=SUAVE, padx=16, pady=12)
        caja.pack(fill="x", pady=(18, 0))
        for i, (nombre, valor, enlace) in enumerate((("Cuándo", "Hoy a las 20:30", None),
                                                      ("Dónde", a["lugar"], "Cómo llegar"),
                                                      ("Costo", a["costo"], None),
                                                      ("Aviso", "Cierra en 3 h 10 min.", None))):
            fila = tk.Frame(caja, bg=SUAVE)
            fila.pack(fill="x", pady=(0 if i == 0 else 8, 0))
            tk.Label(fila, text=nombre, width=9, anchor="w", font=L.chico_negrita, fg=GRIS, bg=SUAVE).pack(
                side="left")
            tk.Label(fila, text=valor, font=L.texto, fg=TINTA, bg=SUAVE).pack(side="left")
            if enlace:
                Enlace(fila, enlace, self.nada("Cómo llegar"), chico=True).pack(side="right")
        titulo(self.c, "Detalles", 2).pack(fill="x", pady=(24, 0))
        Parrafo(self.c, a["detalles"]).pack(fill="x", pady=(4, 0))
        cabeza = tk.Frame(self.c, bg=PAPEL)
        cabeza.pack(fill="x", pady=(26, 0))
        tk.Label(cabeza, text="Quiénes van", font=L.h2, fg=TINTA, bg=PAPEL).pack(side="left")
        marcado(cabeza, "Falta 1 persona").pack(side="right", pady=(4, 0))
        tk.Label(cabeza, text="6 de 7", font=L.chico, fg=GRIS, bg=PAPEL).pack(side="right", padx=(0, 10), pady=(6, 0))
        for texto, lleno in (("Camila Rojas, organiza", True), ("4 personas que vienen con Camila", True),
                             ("Nicolás Pérez (tú)", True), ("1 lugar libre", False)):
            fila = tk.Frame(self.c, bg=PAPEL)
            fila.pack(fill="x", pady=2)
            punto = tk.Canvas(fila, width=12, height=12, bg=PAPEL, highlightthickness=0)
            punto.create_oval(1, 1, 11, 11, fill=VERDE if lleno else RESALTE, outline=VERDE if lleno else "#C9A600")
            punto.pack(side="left", padx=(0, 10))
            tk.Label(fila, text=texto, font=L.texto, fg=TINTA if lleno else GRIS, bg=PAPEL).pack(side="left")
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(20, 0))
        etiqueta(botones, "Ya estás dentro").pack(side="left", padx=(0, 12))
        Boton(botones, "Salirme", self.nada("Salirme"), "secundario").pack(side="left")
        Boton(botones, "Copiar invitación", self.nada("Copiar invitación"), "secundario").pack(side="left",
                                                                                               padx=(10, 0))
        Enlace(botones, "Denunciar este aviso", self.nada("Denunciar"), chico=True, color=GRIS).pack(side="right")
        separador(self.c).pack(fill="x", pady=(30, 0))
        titulo(self.c, "Comentarios (2)", 2).pack(fill="x", pady=(20, 0))
        for nombre, organiza, hace, texto in (("Camila Rojas", True, "hace 40 min", "¿Alguien trae pelota?"),
                                              ("Nicolás Pérez", False, "hace 25 min", "Yo llevo una, nos vemos allá.")):
            bloque = tk.Frame(self.c, bg=PAPEL)
            bloque.pack(fill="x", pady=(12, 0))
            cabeza = tk.Frame(bloque, bg=PAPEL)
            cabeza.pack(fill="x")
            tk.Label(cabeza, text=nombre, font=L.negrita, fg=TINTA, bg=PAPEL).pack(side="left")
            if organiza:
                etiqueta(cabeza, "organiza").pack(side="left", padx=(8, 0))
            tk.Label(cabeza, text=hace, font=L.chico, fg=GRIS, bg=PAPEL).pack(side="left", padx=(8, 0))
            Parrafo(bloque, texto).pack(fill="x", pady=(2, 0))
        tk.Label(self.c, text="Escribe un comentario", font=L.chico_negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(
            fill="x", pady=(20, 5))
        area_texto(self.c).pack(fill="x")
        pie = tk.Frame(self.c, bg=PAPEL)
        pie.pack(fill="x", pady=(8, 0))
        suave(pie, "Máximo 200 caracteres. Se ve con tu nombre.", chico=True).pack(side="left")
        Boton(pie, "Comentar", self.nada("Comentar")).pack(side="right")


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
        self.categoria = "Fútbol"
        Enlace(self.c, "← Volver", self.ir(4), chico=True).pack(anchor="w")
        titulo(self.c, "Publicar un aviso", 1).pack(fill="x", pady=(10, 0))
        suave(self.c, "Cuéntale al resto qué van a hacer y cuántos les faltan. Lo verán todos los estudiantes de la "
                      "ULagos que usan Join In.").pack(fill="x", pady=(4, 0))
        q = self.seccion_form("¿Qué van a hacer?")
        rotulo(q, "Categoría")
        self.categorias = tk.Frame(q, bg=PAPEL)
        self.categorias.pack(fill="x")
        self.pintar_categorias()
        tk.Frame(q, height=14, bg=PAPEL).pack()
        rotulo(q, "Título")
        Campo(q, "Ej: Pichanga 7 vs 7, nos falta uno").pack(fill="x")
        tk.Frame(q, height=14, bg=PAPEL).pack()
        rotulo(q, "Detalles (opcional)")
        area_texto(q).pack(fill="x")
        q = self.seccion_form("¿Cuándo?")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        for texto, valores, ancho in (("Día", ["Hoy, mar 8 dic", "Mañana, mié 9 dic", "Jue 10 dic"], 22),
                                      ("Hora", ["18:00", "19:00", "20:00", "20:30"], 8)):
            col = tk.Frame(fila, bg=PAPEL)
            col.pack(side="left", padx=(0, 18))
            rotulo(col, texto)
            selector = ttk.Combobox(col, values=valores, state="readonly", width=ancho, font=L.texto)
            selector.current(0)
            selector.pack(anchor="w")
        tk.Frame(q, height=14, bg=PAPEL).pack()
        rotulo(q, "El aviso dura")
        duraciones = tk.Frame(q, bg=PAPEL)
        duraciones.pack(fill="x")
        opcion(duraciones, "24 horas", True).pack(side="left", padx=(0, 6))
        opcion(duraciones, "48 horas", False).pack(side="left")
        q = self.seccion_form("¿Dónde?", "Escribe el lugar como lo diría cualquiera. Si lo buscas en el mapa, el "
                                         "aviso tendrá «Cómo llegar».")
        rotulo(q, "Lugar")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        Boton(fila, "Buscar en el mapa", self.nada("Buscar en el mapa"), "secundario", alto=40).pack(side="right",
                                                                                                   padx=(10, 0))
        Campo(fila, "Ej: Cancha sintética Campus Chuyaca").pack(side="left", fill="x", expand=True)
        q = self.seccion_form("¿Cuántos son?", "Cuenta a todos, contigo incluido (máximo 40).")
        fila = tk.Frame(q, bg=PAPEL)
        fila.pack(fill="x")
        for texto, valor in (("Ya somos", 1), ("Necesitamos en total", 4)):
            col = tk.Frame(fila, bg=PAPEL)
            col.pack(side="left", padx=(0, 36))
            rotulo(col, texto)
            contador = tk.Frame(col, bg=PAPEL)
            contador.pack(anchor="w")
            Boton(contador, "−", self.nada("Cambiar el número"), "secundario", ancho=38, letra=L.h3).pack(side="left")
            tk.Label(contador, text=str(valor), width=3, font=L.h2, fg=TINTA, bg=PAPEL).pack(side="left", padx=4)
            Boton(contador, "+", self.nada("Cambiar el número"), "secundario", ancho=38, letra=L.h3).pack(side="left")
        faltan = tk.Frame(q, bg=PAPEL)
        faltan.pack(fill="x", pady=(12, 0))
        marcado(faltan, "Faltan 3 personas").pack(side="left")
        puntos(faltan, 1, 4).pack(side="left", padx=(12, 0), pady=(4, 0))
        q = self.seccion_form("¿Tiene costo?")
        opciones = tk.Frame(q, bg=PAPEL)
        opciones.pack(fill="x")
        opcion(opciones, "Gratis", True).pack(side="left", padx=(0, 6))
        opcion(opciones, "Con costo", False).pack(side="left")
        separador(self.c).pack(fill="x", pady=(26, 0))
        titulo(self.c, "Así se verá en la lista", 2).pack(fill="x", pady=(18, 8))
        lista(self.c, [{"titulo": "Tu título", "categoria": self.categoria, "dia": "Hoy", "hora": "20:00",
                        "lugar": "El lugar", "organiza": "Nicolás Pérez", "costo": "Gratis", "van": 1, "total": 4,
                        "mio": True}])
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(22, 10))
        Boton(botones, "Publicar aviso", self.ir(7), alto=42, letra=L.negrita, ancho=170).pack(side="left")
        Enlace(botones, "Cancelar", self.ir(4), color=GRIS).pack(side="left", padx=(16, 0))

    def pintar_categorias(self) -> None:
        for hijo in self.categorias.winfo_children():
            hijo.destroy()
        filas = [list(COLORES)[:5], list(COLORES)[5:]]
        for nombres in filas:
            fila = tk.Frame(self.categorias, bg=PAPEL)
            fila.pack(fill="x", pady=(0, 6))
            for nombre in nombres:
                opcion(fila, nombre, nombre == self.categoria, lambda n=nombre: self.elegir(n)).pack(side="left",
                                                                                                     padx=(0, 6))

    def elegir(self, nombre) -> None:
        self.categoria = nombre
        self.pintar_categorias()


class V07Publicado(Ventana):
    nombre = "Aviso publicado"

    def construir(self) -> None:
        titulo(self.c, "Publicar un aviso", 1).pack(fill="x")
        caja = tk.Frame(self.c, bg=VERDE_SUAVE, padx=16, pady=12)
        caja.pack(fill="x", pady=(20, 0))
        tk.Label(caja, text="¡Listo, tu aviso está publicado!", font=L.h2, fg=VERDE, bg=VERDE_SUAVE,
                 anchor="w").pack(fill="x")
        Parrafo(caja, "Ya aparece en la lista para todos. En «Mi buzón» ves cómo se va llenando. Si quieres que se "
                      "llene más rápido, copia la invitación y mándala a tus grupos.").pack(fill="x", pady=(4, 0))
        lista(self.c, [MIO])
        botones = tk.Frame(self.c, bg=PAPEL)
        botones.pack(fill="x", pady=(18, 0))
        Boton(botones, "Ver el aviso", self.ir(5)).pack(side="left")
        Boton(botones, "Copiar invitación", self.nada("Copiar invitación"), "secundario").pack(side="left",
                                                                                               padx=(10, 0))
        Enlace(botones, "Volver a los avisos", self.ir(4)).pack(side="left", padx=(16, 0))


class V08Buzon(Ventana):
    nombre = "Mi buzón"
    seccion = 8

    def construir(self) -> None:
        self.pestana = "me_uni"
        titulo(self.c, "Mi buzón", 1).pack(fill="x")
        suave(self.c, "Los avisos a los que te sumaste y los que publicaste, aunque ya no estén en la lista. Se "
                      "quedan aquí hasta un poco después del evento.").pack(fill="x", pady=(4, 0))
        self.pestanas = tk.Frame(self.c, bg=PAPEL)
        self.pestanas.pack(fill="x", pady=(18, 16))
        self.zona = tk.Frame(self.c, bg=PAPEL)
        self.zona.pack(fill="x")
        self.pintar()

    def pintar(self) -> None:
        for marco in (self.pestanas, self.zona):
            for hijo in marco.winfo_children():
                hijo.destroy()
        me_uni = [a for a in AVISOS if a.get("dentro")]
        opcion(self.pestanas, f"Me sumé ({len(me_uni)})", self.pestana == "me_uni",
               lambda: self.cambiar("me_uni")).pack(side="left", padx=(0, 6))
        opcion(self.pestanas, "Organizo (1)", self.pestana == "organizo", lambda: self.cambiar("organizo")).pack(
            side="left")
        if self.pestana == "me_uni":
            lista(self.zona, me_uni, self.ir(5),
                  lambda a: ("Estás anotado: todavía " + ("falta 1 persona" if a["total"] - a["van"] == 1
                                                          else f"faltan {a['total'] - a['van']} personas"),
                             "Se quita de tu buzón 3 horas después del evento."))
        else:
            lista(self.zona, [MIO], self.ir(5),
                  lambda a: ("Buscando gente: cierra en 23 h 10 min", "Lo verás aquí hasta mañana a las 17:30."))

    def cambiar(self, pestana) -> None:
        self.pestana = pestana
        self.pintar()


class V09Clave(Ventana):
    nombre = "Clave de administración"
    ancho = 460

    def construir(self) -> None:
        Enlace(self.c, "← Volver", self.ir(4), chico=True).pack(anchor="w")
        titulo(self.c, "Administración", 1).pack(fill="x", pady=(10, 0))
        suave(self.c, "Solo para quien administra Join In. Escribe la clave de administración.").pack(fill="x",
                                                                                                     pady=(4, 18))
        rotulo(self.c, "Clave")
        Campo(self.c, "", oculto=True).pack(fill="x")
        Boton(self.c, "Entrar", self.ir(10)).pack(fill="x", pady=(14, 0))


class V10Admin(Ventana):
    nombre = "Panel de administración"
    ancho = 900

    def construir(self) -> None:
        self.seccion_admin = "Resumen"
        cabeza = tk.Frame(self.c, bg=PAPEL)
        cabeza.pack(fill="x")
        tk.Label(cabeza, text="Administración", font=L.h1, fg=TINTA, bg=PAPEL).pack(side="left")
        Enlace(cabeza, "Salir de la administración", self.ir(4), chico=True, color=GRIS).pack(side="right",
                                                                                            pady=(12, 0))
        self.menu = tk.Frame(self.c, bg=PAPEL)
        self.menu.pack(fill="x", pady=(14, 6))
        separador(self.c).pack(fill="x", pady=(8, 0))
        self.zona = tk.Frame(self.c, bg=PAPEL)
        self.zona.pack(fill="x", pady=(18, 0))
        self.pintar()

    def pintar(self) -> None:
        for marco in (self.menu, self.zona):
            for hijo in marco.winfo_children():
                hijo.destroy()
        for nombre in ("Resumen", "Denuncias", "Palabras del filtro", "Bloqueados", "Todos los avisos",
                       "Correos en uso"):
            opcion(self.menu, nombre, nombre == self.seccion_admin, lambda n=nombre: self.ir_a(n)).pack(
                side="left", padx=(0, 6))
        z = self.zona
        if self.seccion_admin == "Resumen":
            grilla = tk.Frame(z, bg=PAPEL)
            grilla.pack(fill="x")
            for i, (n, texto) in enumerate(((6, "avisos abiertos ahora"), (6, "avisos publicados en 7 días"),
                                            (3, "personas que se sumaron en 7 días"),
                                            (1, "avisos con denuncias por revisar"),
                                            (0, "textos bloqueados por el filtro en 7 días"),
                                            (0, "avisos cancelados en 7 días"))):
                caja = tk.Frame(grilla, bg=SUAVE, padx=16, pady=12)
                caja.grid(row=i // 3, column=i % 3, sticky="nsew", padx=(0 if i % 3 == 0 else 6, 0), pady=(0, 6))
                tk.Label(caja, text=str(n), font=L.cifra, fg=TINTA, bg=SUAVE, anchor="w").pack(fill="x")
                tk.Label(caja, text=texto, font=L.chico, fg=GRIS, bg=SUAVE, anchor="w").pack(fill="x")
            for col in range(3):
                grilla.columnconfigure(col, weight=1, uniform="cifras")
        elif self.seccion_admin == "Denuncias":
            lista(z, [AVISOS[2]])
            caja = tk.Frame(z, bg=ROJO_SUAVE, padx=16, pady=10)
            caja.pack(fill="x")
            tk.Label(caja, text="Spam o publicidad (hace 1 h): «Ya hay otro igual»", font=L.chico, fg=TINTA,
                     bg=ROJO_SUAVE, anchor="w").pack(fill="x")
            botones = tk.Frame(z, bg=PAPEL)
            botones.pack(fill="x", pady=(8, 0))
            Boton(botones, "Está bien, descartar denuncias", self.nada("Descartar"), "secundario").pack(side="left")
            Boton(botones, "Sacar de la lista", self.nada("Sacar de la lista"), "peligro").pack(side="left",
                                                                                               padx=(10, 0))
        elif self.seccion_admin == "Palabras del filtro":
            Parrafo(z, "El filtro trae de fábrica 586 palabras, 86 frases y 255 reglas de contexto. Aquí puedes sumar "
                       "reglas propias sin tocar el código.", color=GRIS).pack(fill="x")
            titulo(z, "Agregar una regla", 3).pack(fill="x", pady=(20, 8))
            formulario = tk.Frame(z, bg=PAPEL)
            formulario.pack(fill="x")
            for i, (texto, ayuda) in enumerate((("Palabra o frase", "Ej: pico"),
                                                ("Solo si aparece cerca de (opcional)", "Ej: chupa, mi, tu"),
                                                ("Menos en (opcional)", "Ej: hora pico, y pico"))):
                col = tk.Frame(formulario, bg=PAPEL)
                col.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0))
                rotulo(col, texto)
                Campo(col, ayuda).pack(fill="x")
                formulario.columnconfigure(i, weight=1, uniform="regla")
            Boton(z, "Agregar regla", self.nada("Agregar regla")).pack(anchor="w", pady=(12, 0))
        elif self.seccion_admin == "Bloqueados":
            for campo, hace, texto, palabra in (("Título", "hace 2 h", "Pichanga de puros c*****", "c*****"),
                                                ("Comentario", "ayer", "Ese equipo es pura m****", "m****")):
                fila = tk.Frame(z, bg=PAPEL, pady=8)
                fila.pack(fill="x")
                cabeza = tk.Frame(fila, bg=PAPEL)
                cabeza.pack(fill="x")
                tk.Label(cabeza, text=campo, font=L.chico_negrita, fg=TINTA, bg=PAPEL).pack(side="left")
                tk.Label(cabeza, text=hace, font=L.chico, fg=GRIS, bg=PAPEL).pack(side="left", padx=(8, 0))
                etiqueta(cabeza, palabra, ROJO, ROJO_SUAVE).pack(side="right")
                Parrafo(fila, texto).pack(fill="x", pady=(2, 0))
                separador(z).pack(fill="x")
        elif self.seccion_admin == "Todos los avisos":
            lista(z, AVISOS[:3])
            Boton(z, "Borrar todos", self.nada("Borrar todos"), "peligro", alto=32).pack(anchor="e", pady=(12, 0))
        else:
            for nombre, correo in (("Camila Rojas", "camila.rojas@alumnos.ulagos.cl"),
                                   ("Matías Soto", "matias.soto@alumnos.ulagos.cl"),
                                   ("Nicolás Pérez", "nicolas.perez@alumnos.ulagos.cl")):
                fila = tk.Frame(z, bg=PAPEL, pady=8)
                fila.pack(fill="x")
                texto = tk.Frame(fila, bg=PAPEL)
                texto.pack(side="left", fill="x", expand=True)
                tk.Label(texto, text=nombre, font=L.negrita, fg=TINTA, bg=PAPEL, anchor="w").pack(fill="x")
                tk.Label(texto, text=f"{correo}   Último uso: hoy", font=L.chico, fg=GRIS, bg=PAPEL,
                         anchor="w").pack(fill="x")
                Boton(fila, "Liberar", self.nada("Liberar"), "secundario", alto=32).pack(side="right")
                separador(z).pack(fill="x")

    def ir_a(self, nombre) -> None:
        self.seccion_admin = nombre
        self.pintar()


VENTANAS = [V01Ingreso, V02Codigo, V03Nombre, V04Avisos, V05Aviso, V06Publicar, V07Publicado, V08Buzon, V09Clave,
            V10Admin]


def main() -> None:
    global L
    registrar_letras()
    raiz = tk.Tk(className="JoinInPrototipo")
    ancho = min(1060, int(raiz.winfo_screenwidth() * 0.92))
    alto = min(760, int(raiz.winfo_screenheight() * 0.86))
    raiz.geometry(f"{ancho}x{alto}")
    raiz.minsize(min(860, ancho), min(560, alto))
    L = preparar_letras(raiz)
    proto = Prototipo(raiz)
    inicial = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1
    proto.mostrar(max(1, min(inicial, len(VENTANAS))))
    raiz.mainloop()


if __name__ == "__main__":
    main()
