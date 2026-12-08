"""
Piezas de la interfaz que se repiten: botones, campos, la página que se
desplaza, la fila de un aviso, los puntitos de los cupos.

Todo es Tkinter puro. Los botones se dibujan en un Canvas para que tengan las
esquinas redondeadas y los mismos colores en Windows, Mac y Linux (el
tk.Button de Mac no acepta colores de fondo).
"""

from __future__ import annotations

import sys
import tkinter as tk
from datetime import datetime
from tkinter import ttk
from typing import Callable

from . import estilo as e
from . import formato as f


def L():
    """Las letras del programa (las arma estilo.preparar al abrir la ventana)."""
    return e.LETRAS


def fondo_de(widget: tk.Misc) -> str:
    try:
        return widget.cget("bg")
    except tk.TclError:
        return e.PAPEL


def redondeado(lienzo: tk.Canvas, x1, y1, x2, y2, r, **opciones):
    """Un rectángulo con esquinas redondeadas (polígono suavizado)."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    puntos = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
        x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return lienzo.create_polygon(puntos, smooth=True, **opciones)


# ----------------------------------------------------------------------------- botones

ESTILOS_BOTON = {
    "principal": (e.VERDE, e.BLANCO, e.VERDE, e.VERDE_OSCURO, e.VERDE_OSCURO),
    "secundario": (e.BLANCO, e.TINTA, "#C5CCC2", e.SUAVE, "#9DA69A"),
    "peligro": (e.BLANCO, e.ROJO, "#E2B5AB", e.ROJO_SUAVE, e.ROJO),
    "destacado": (e.AMARILLO, e.TINTA, e.TINTA, "#F5C400", e.TINTA),
    "pastilla": (e.BLANCO, e.TINTA, e.LINEA, e.SUAVE, "#B8C0B5"),
    "pastilla_activa": (e.VERDE, e.BLANCO, e.VERDE, e.VERDE_OSCURO, e.VERDE_OSCURO),
}


class Boton(tk.Canvas):
    """
    Botón con esquinas redondeadas. Se activa con clic, Enter o la barra
    espaciadora (cuando tiene el foco, con Tab).
    """

    def __init__(self, padre, texto: str, comando: Callable | None = None, estilo: str = "principal",
                 alto: int = 38, radio: int = 8, letra=None, ancho: int | None = None, icono: str = ""):
        self.letra = letra or L().boton
        alto, radio = e.px(alto), e.px(radio)
        ancho = e.px(ancho) if ancho else None
        self.texto = texto
        self.icono = icono
        self.comando = comando
        self.estilo = estilo
        self.activo = True
        self._encima = False
        self._foco = False
        self.radio = radio
        rotulo = (icono + "  " if icono else "") + texto
        ancho = ancho or self.letra.measure(rotulo) + e.px(34)
        super().__init__(padre, width=ancho, height=alto, bg=fondo_de(padre), highlightthickness=0, bd=0,
                         cursor="hand2", takefocus=1)
        self._rotulo = rotulo
        self.bind("<Enter>", lambda ev: self._marcar(encima=True))
        self.bind("<Leave>", lambda ev: self._marcar(encima=False))
        self.bind("<ButtonRelease-1>", self._soltar)
        self.bind("<Return>", lambda ev: self.invocar())
        self.bind("<space>", lambda ev: self.invocar())
        self.bind("<FocusIn>", lambda ev: self._marcar(foco=True))
        self.bind("<FocusOut>", lambda ev: self._marcar(foco=False))
        self.bind("<Configure>", lambda ev: self._dibujar())
        self._dibujar()

    def _soltar(self, evento) -> None:
        if 0 <= evento.x <= self.winfo_width() and 0 <= evento.y <= self.winfo_height():
            self.invocar()

    def invocar(self) -> None:
        if self.activo and self.comando is not None:
            self.comando()

    def _marcar(self, encima: bool | None = None, foco: bool | None = None) -> None:
        if encima is not None:
            self._encima = encima
        if foco is not None:
            self._foco = foco
        self._dibujar()

    def _dibujar(self) -> None:
        self.delete("all")
        ancho = self.winfo_width() if self.winfo_width() > 1 else int(self["width"])
        alto = self.winfo_height() if self.winfo_height() > 1 else int(self["height"])
        fondo, texto, borde, fondo_encima, borde_encima = ESTILOS_BOTON[self.estilo]
        if not self.activo:
            fondo, texto, borde = (e.SUAVE, "#8E978F", e.LINEA)
        elif self._encima:
            fondo, borde = fondo_encima, borde_encima
        if self._foco:
            redondeado(self, 0, 0, ancho - 1, alto - 1, self.radio + 2, fill="", outline="#7FB496", width=2)
            redondeado(self, 3, 3, ancho - 4, alto - 4, self.radio, fill=fondo, outline=borde)
        else:
            redondeado(self, 1, 1, ancho - 2, alto - 2, self.radio, fill=fondo, outline=borde)
        self.create_text(ancho / 2, alto / 2, text=self._rotulo, fill=texto, font=self.letra)

    def configurar(self, texto: str | None = None, activo: bool | None = None, estilo: str | None = None,
                   comando: Callable | None = None) -> None:
        if texto is not None:
            self.texto = texto
            self._rotulo = (self.icono + "  " if self.icono else "") + texto
            self.configure(width=self.letra.measure(self._rotulo) + e.px(34))
        if activo is not None:
            self.activo = activo
            self.configure(cursor="hand2" if activo else "arrow")
        if estilo is not None:
            self.estilo = estilo
        if comando is not None:
            self.comando = comando
        self._dibujar()


class Enlace(tk.Label):
    """Texto verde subrayado que se puede tocar, como en una página."""

    def __init__(self, padre, texto: str, comando: Callable | None = None, chico: bool = False,
                 color: str = e.VERDE, **opciones):
        super().__init__(padre, text=texto, fg=color, bg=fondo_de(padre), cursor="hand2",
                         font=L().enlace_chico if chico else L().enlace, takefocus=1, **opciones)
        self.texto = texto
        self.comando = comando
        self.bind("<Button-1>", lambda ev: self.invocar())
        self.bind("<Return>", lambda ev: self.invocar())
        self.bind("<Enter>", lambda ev: self.configure(fg=e.VERDE_OSCURO if color == e.VERDE else color))
        self.bind("<Leave>", lambda ev: self.configure(fg=color))

    def invocar(self) -> None:
        if self.comando is not None:
            self.comando()


class Opcion(Boton):
    """Una pastilla que se puede elegir (filtros, categorías, duración, costo)."""

    def __init__(self, padre, texto: str, elegida: bool, comando: Callable | None = None):
        super().__init__(padre, texto, comando, estilo="pastilla_activa" if elegida else "pastilla",
                         alto=32, radio=16, letra=L().chico_negrita)
        self.elegida = elegida


# ----------------------------------------------------------------------------- textos

class Parrafo(tk.Label):
    """Texto que se ajusta al ancho disponible (hay que empaquetarlo con fill='x')."""

    def __init__(self, padre, texto: str = "", letra=None, color: str = e.TINTA, **opciones):
        super().__init__(padre, text=texto, font=letra or L().texto, fg=color, bg=fondo_de(padre),
                         justify="left", anchor="w", **opciones)
        self.bind("<Configure>", lambda ev: self.configure(wraplength=max(ev.width - 2, 50)))


def titulo(padre, texto: str, nivel: int = 1, color: str = e.TINTA, **opciones) -> Parrafo:
    letra = {0: L().portada, 1: L().h1, 2: L().h2, 3: L().h3}[nivel]
    return Parrafo(padre, texto, letra=letra, color=color, **opciones)


def suave(padre, texto: str, chico: bool = False, **opciones) -> Parrafo:
    return Parrafo(padre, texto, letra=L().chico if chico else L().texto, color=e.GRIS, **opciones)


def marcado(padre, texto: str, chico: bool = False) -> tk.Label:
    """Texto con fondo amarillo, como pasado con destacador."""
    rotulo = tk.Label(padre, text=texto, bg=e.RESALTE, fg=e.TINTA, padx=5, pady=1,
                      font=L().chico_negrita if chico else L().texto_negrita)
    rotulo.fondo_fijo = True
    return rotulo


def etiqueta(padre, texto: str, color: str = e.VERDE, fondo: str = e.VERDE_SUAVE) -> tk.Label:
    rotulo = tk.Label(padre, text=texto, bg=fondo, fg=color, padx=7, pady=1, font=L().chico_negrita)
    rotulo.fondo_fijo = True
    return rotulo


def separador(padre, alto: int = 1, color: str = e.LINEA) -> tk.Frame:
    return tk.Frame(padre, height=alto, bg=color)


def categoria(padre, clave: str, nombre: str) -> tk.Frame:
    """El cuadradito de color de la categoría y su nombre."""
    marco = tk.Frame(padre, bg=fondo_de(padre))
    cuadro = tk.Frame(marco, width=e.px(9), height=e.px(9), bg=e.color_de(clave))
    cuadro.fondo_fijo = True
    cuadro.pack(side="left", padx=(0, 6), pady=(2, 0))
    tk.Label(marco, text=nombre, fg=e.color_de(clave), bg=fondo_de(padre), font=L().chico_negrita).pack(side="left")
    return marco


# ----------------------------------------------------------------------------- campos

class Campo(tk.Frame):
    """Un campo de texto con borde, espacio interior y texto de ayuda gris."""

    def __init__(self, padre, ayuda: str = "", oculto: bool = False, largo_max: int | None = None,
                 al_cambiar: Callable | None = None, al_enter: Callable | None = None, ancho: int | None = None):
        super().__init__(padre, bg=e.BLANCO, highlightthickness=1, highlightbackground="#C5CCC2",
                         highlightcolor="#C5CCC2")
        self.ayuda = ayuda
        self.largo_max = largo_max
        self.al_cambiar = al_cambiar
        self._oculto = oculto
        self._con_ayuda = False
        self.variable = tk.StringVar(self)
        self.entrada = tk.Entry(self, textvariable=self.variable, relief="flat", bd=0, bg=e.BLANCO, fg=e.TINTA,
                                insertbackground=e.TINTA, highlightthickness=0, font=L().texto,
                                width=ancho or 20)
        self.entrada.pack(fill="x", padx=e.px(10), ipady=e.px(7))
        self.entrada.bind("<FocusIn>", self._entrar)
        self.entrada.bind("<FocusOut>", self._salir)
        if al_enter is not None:
            self.entrada.bind("<Return>", lambda ev: al_enter())
        self.variable.trace_add("write", self._cambio)
        self._salir()

    def _entrar(self, evento=None) -> None:
        self.configure(highlightbackground=e.VERDE, highlightcolor=e.VERDE, highlightthickness=2)
        if self._con_ayuda:
            self._con_ayuda = False
            self.variable.set("")
            self.entrada.configure(fg=e.TINTA, show="•" if self._oculto else "")

    def _salir(self, evento=None) -> None:
        self.configure(highlightbackground="#C5CCC2", highlightcolor="#C5CCC2", highlightthickness=1)
        if not self.variable.get() and self.ayuda:
            self._con_ayuda = True
            self.entrada.configure(fg="#8A938C", show="")
            self.variable.set(self.ayuda)

    def _cambio(self, *args) -> None:
        if self._con_ayuda:
            return
        texto = self.variable.get()
        if self.largo_max and len(texto) > self.largo_max:
            self.variable.set(texto[: self.largo_max])
            return
        if self.al_cambiar is not None:
            self.al_cambiar()

    @property
    def valor(self) -> str:
        return "" if self._con_ayuda else self.variable.get()

    def poner(self, texto: str) -> None:
        if self._con_ayuda:
            self._con_ayuda = False
            self.entrada.configure(fg=e.TINTA, show="•" if self._oculto else "")
        self.variable.set(texto)
        if not texto and self.focus_get() is not self.entrada:
            self._salir()

    def enfocar(self) -> None:
        self.entrada.focus_set()


class AreaTexto(tk.Frame):
    """Un cuadro de varias líneas, con el mismo borde que Campo."""

    def __init__(self, padre, lineas: int = 4, largo_max: int | None = None, al_cambiar: Callable | None = None):
        super().__init__(padre, bg=e.BLANCO, highlightthickness=1, highlightbackground="#C5CCC2",
                         highlightcolor="#C5CCC2")
        self.largo_max = largo_max
        self.al_cambiar = al_cambiar
        self.texto = tk.Text(self, height=lineas, relief="flat", bd=0, bg=e.BLANCO, fg=e.TINTA, wrap="word",
                             insertbackground=e.TINTA, highlightthickness=0, font=L().texto, padx=e.px(10), pady=e.px(8),
                             width=20, undo=True)
        self.texto.pack(fill="both", expand=True)
        self.texto.bind("<FocusIn>", lambda ev: self.configure(highlightbackground=e.VERDE,
                                                                highlightcolor=e.VERDE, highlightthickness=2))
        self.texto.bind("<FocusOut>", lambda ev: self.configure(highlightbackground="#C5CCC2",
                                                                 highlightcolor="#C5CCC2", highlightthickness=1))
        self.texto.bind("<<Modified>>", self._cambio)

    def _cambio(self, evento=None) -> None:
        if not self.texto.edit_modified():
            return
        self.texto.edit_modified(False)
        contenido = self.valor
        if self.largo_max and len(contenido) > self.largo_max:
            self.poner(contenido[: self.largo_max])
        if self.al_cambiar is not None:
            self.al_cambiar()

    @property
    def valor(self) -> str:
        return self.texto.get("1.0", "end-1c")

    def poner(self, contenido: str) -> None:
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", contenido)


class Contador(tk.Frame):
    """Un número con «−» y «+» (cuántos son, cuántos necesitan)."""

    def __init__(self, padre, valor: int, minimo: int, maximo: int, al_cambiar: Callable | None = None):
        super().__init__(padre, bg=fondo_de(padre))
        self.valor, self.minimo, self.maximo = valor, minimo, maximo
        self.al_cambiar = al_cambiar
        self.menos = Boton(self, "−", lambda: self.mover(-1), estilo="secundario", ancho=38, letra=L().h3)
        self.menos.pack(side="left")
        self.numero = tk.Label(self, text=str(valor), width=3, font=L().h2, bg=fondo_de(padre), fg=e.TINTA)
        self.numero.pack(side="left", padx=4)
        self.mas = Boton(self, "+", lambda: self.mover(1), estilo="secundario", ancho=38, letra=L().h3)
        self.mas.pack(side="left")

    def mover(self, paso: int) -> None:
        self.poner(self.valor + paso)
        if self.al_cambiar is not None:
            self.al_cambiar()

    def poner(self, valor: int) -> None:
        self.valor = max(self.minimo, min(self.maximo, valor))
        self.numero.configure(text=str(self.valor))


# ----------------------------------------------------------------------------- contenedores

class Flujo(tk.Frame):
    """Pone sus hijos uno al lado del otro y salta de línea cuando no caben."""

    def __init__(self, padre, espacio_x: int = 8, espacio_y: int = 8):
        super().__init__(padre, bg=fondo_de(padre), height=1)
        self.espacio_x, self.espacio_y = espacio_x, espacio_y
        self.hijos: list[tk.Widget] = []
        self.bind("<Configure>", lambda ev: self.ordenar())

    def agregar(self, hijo: tk.Widget) -> tk.Widget:
        self.hijos.append(hijo)
        self.after_idle(self.ordenar)
        return hijo

    def vaciar(self) -> None:
        for hijo in self.hijos:
            hijo.destroy()
        self.hijos = []
        self.configure(height=1)

    def ordenar(self) -> None:
        if not self.winfo_exists():
            return
        ancho = max(self.winfo_width(), 200)
        x = y = alto_fila = 0
        for hijo in self.hijos:
            w, h = hijo.winfo_reqwidth(), hijo.winfo_reqheight()
            if x > 0 and x + w > ancho:
                x, y, alto_fila = 0, y + alto_fila + self.espacio_y, 0
            hijo.place(x=x, y=y)
            x += w + self.espacio_x
            alto_fila = max(alto_fila, h)
        alto = y + alto_fila
        if int(self.cget("height")) != max(alto, 1):
            self.configure(height=max(alto, 1))


class Pagina(tk.Frame):
    """
    Lo que se desplaza con la rueda del mouse: una columna de ancho máximo
    ANCHO_COLUMNA centrada en la ventana, como una página web.
    """

    def __init__(self, padre, ancho_max: int = e.ANCHO_COLUMNA, margen: int = 28):
        super().__init__(padre, bg=e.PAPEL)
        self.ancho_max, self.margen = e.px(ancho_max), e.px(margen)
        self.lienzo = tk.Canvas(self, bg=e.PAPEL, highlightthickness=0, bd=0)
        self.barra = ttk.Scrollbar(self, orient="vertical", command=self.lienzo.yview)
        self.lienzo.configure(yscrollcommand=self._barra)
        self.lienzo.pack(side="left", fill="both", expand=True)
        self.cuerpo = tk.Frame(self.lienzo, bg=e.PAPEL)
        self._ventana = self.lienzo.create_window(0, 0, window=self.cuerpo, anchor="nw")
        self.cuerpo.bind("<Configure>", lambda ev: self._region())
        self.lienzo.bind("<Configure>", self._ajustar)
        self.bind("<Enter>", lambda ev: self._rueda(True))
        self.bind("<Leave>", lambda ev: self._rueda(False))
        self._barra_visible = False

    def _ajustar(self, evento) -> None:
        ancho = max(min(evento.width - 2 * self.margen, self.ancho_max), e.px(300))
        self.lienzo.coords(self._ventana, max((evento.width - ancho) // 2, 0), e.px(26))
        self.lienzo.itemconfigure(self._ventana, width=ancho)
        self._region()

    def _region(self) -> None:
        alto = self.cuerpo.winfo_reqheight() + e.px(26 + 48)
        self.lienzo.configure(scrollregion=(0, 0, self.lienzo.winfo_width(), alto))

    def _barra(self, inicio: str, fin: str) -> None:
        self.barra.set(inicio, fin)
        hace_falta = not (float(inicio) <= 0.0 and float(fin) >= 1.0)
        if hace_falta != self._barra_visible:
            self._barra_visible = hace_falta
            if hace_falta:
                self.barra.pack(side="right", fill="y", before=self.lienzo)
            else:
                self.barra.pack_forget()

    def _rueda(self, activa: bool) -> None:
        if activa:
            self.bind_all("<MouseWheel>", self._girar)
            self.bind_all("<Button-4>", lambda ev: self.desplazar(-3))
            self.bind_all("<Button-5>", lambda ev: self.desplazar(3))
        else:
            for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.unbind_all(evento)

    def _girar(self, evento) -> None:
        if sys.platform == "darwin":
            self.desplazar(-evento.delta)
        else:
            self.desplazar(-int(evento.delta / 120) * 3)

    def desplazar(self, lineas: int) -> None:
        if self._barra_visible:
            self.lienzo.yview_scroll(lineas, "units")

    def arriba(self) -> None:
        self.lienzo.yview_moveto(0)

    def vaciar(self) -> None:
        for hijo in self.cuerpo.winfo_children():
            hijo.destroy()


class Caja(tk.Frame):
    """Un bloque con fondo gris muy suave, para datos (cuándo, dónde, costo)."""

    def __init__(self, padre, color: str = e.SUAVE, relleno: int = 16):
        super().__init__(padre, bg=color, padx=relleno, pady=relleno - 4)


def fila_dato(padre, nombre: str, valor: str, enlace: tuple[str, Callable] | None = None) -> tk.Frame:
    """Una fila «Cuándo   hoy a las 20:30» de una Caja."""
    fila = tk.Frame(padre, bg=fondo_de(padre))
    tk.Label(fila, text=nombre, width=9, anchor="w", font=L().chico_negrita, fg=e.GRIS,
             bg=fondo_de(padre)).pack(side="left", anchor="n", pady=(2, 0))
    Parrafo(fila, valor).pack(side="left", fill="x", expand=True)
    if enlace is not None:
        Enlace(fila, enlace[0], enlace[1], chico=True).pack(side="right", anchor="n", padx=(8, 0), pady=(2, 0))
    return fila


# ----------------------------------------------------------------------------- la marca

class Ficha(tk.Canvas):
    """La ficha amarilla con «+1»: el que falta."""

    def __init__(self, padre, tam: int = 30, texto: str = "+1"):
        tam = e.px(tam)
        super().__init__(padre, width=tam, height=tam, bg=fondo_de(padre), highlightthickness=0, bd=0)
        borde = max(2, round(tam / 16))
        redondeado(self, borde / 2, borde / 2, tam - borde / 2, tam - borde / 2, tam * 0.28,
                   fill=e.AMARILLO, outline=e.TINTA, width=borde)
        letra = (L().serif, -max(12, round(tam * 0.42)), "bold")  # en píxeles
        self.create_text(tam / 2, tam / 2 + 1, text=texto, fill=e.TINTA, font=letra)


# ----------------------------------------------------------------------------- cupos y avisos

class Cupos(tk.Canvas):
    """
    Un puntito por persona: verdes los que ya van, amarillos los que faltan.
    Con más de 14 cupos, una barra.
    """

    MAX_PUNTOS = 14

    def __init__(self, padre, ocupados: int, necesarias: int, tam: int = 9):
        ocupados = max(0, min(ocupados, necesarias))
        tam = e.px(tam)
        if necesarias <= self.MAX_PUNTOS:
            ancho = necesarias * (tam + 4)
        else:
            ancho = e.px(120)
        super().__init__(padre, width=ancho, height=tam + 2, bg=fondo_de(padre), highlightthickness=0, bd=0)
        if necesarias <= self.MAX_PUNTOS:
            for i in range(necesarias):
                x = i * (tam + 4) + 1
                if i < ocupados:
                    self.create_oval(x, 1, x + tam, tam + 1, fill=e.VERDE, outline=e.VERDE)
                else:
                    self.create_oval(x, 1, x + tam, tam + 1, fill=e.RESALTE, outline="#C9A600")
        else:
            lleno = round(ancho * ocupados / necesarias)
            redondeado(self, 1, 2, ancho - 1, tam, 4, fill=e.RESALTE, outline="#C9A600")
            if lleno > 2:
                redondeado(self, 1, 2, lleno, tam, 4, fill=e.VERDE, outline=e.VERDE)


def pintar_fondo(widget: tk.Misc, color: str) -> None:
    """Cambia el fondo de un marco y de todo lo que tiene adentro (para el efecto al pasar el mouse)."""
    if not getattr(widget, "fondo_fijo", False):
        try:
            widget.configure(bg=color)
        except tk.TclError:
            pass
    for hijo in widget.winfo_children():
        pintar_fondo(hijo, color)


class FilaAviso(tk.Frame):
    """
    Un aviso en la lista: a la izquierda el día y la hora; al medio el título,
    la categoría y el lugar; a la derecha cuántos faltan. Se abre con un clic.
    """

    def __init__(self, padre, aviso: dict, momento: datetime, al_abrir: Callable | None = None,
                 nota: tuple[str, str] | None = None):
        super().__init__(padre, bg=e.PAPEL, cursor="hand2" if al_abrir else "")
        self.aviso = aviso
        self.al_abrir = al_abrir
        inicio = f.leer_fecha(aviso["inicio_evento"])
        dias = (inicio.date() - momento.date()).days
        dia = "Hoy" if dias == 0 else "Mañana" if dias == 1 else f"{f.DIAS[inicio.weekday()]} {inicio.day}"
        if dias < 0:
            dia = f"{inicio.day} {f.MESES[inicio.month - 1]}"

        cuando = tk.Frame(self, bg=e.PAPEL, width=max(e.px(78), L().texto_negrita.measure("Mañana") + e.px(12)))
        cuando.pack(side="left", fill="y", padx=(4, 12), pady=14)
        cuando.pack_propagate(False)
        tk.Label(cuando, text=dia, font=L().texto_negrita, fg=e.TINTA, bg=e.PAPEL, anchor="w").pack(fill="x")
        tk.Label(cuando, text=inicio.strftime("%H:%M"), font=L().h3, fg=e.GRIS, bg=e.PAPEL,
                 anchor="w").pack(fill="x")

        derecha = tk.Frame(self, bg=e.PAPEL)
        derecha.pack(side="right", anchor="n", padx=(12, 4), pady=14)
        if aviso.get("cancelado"):
            etiqueta(derecha, "Cancelado", e.ROJO, e.ROJO_SUAVE).pack(anchor="e")
        elif aviso["cupos_libres"] <= 0:
            etiqueta(derecha, "Completo").pack(anchor="e")
        else:
            marcado(derecha, f.texto_faltan(aviso["cupos_libres"]).replace(" personas", "").replace(" persona", ""),
                    ).pack(anchor="e")
        Cupos(derecha, aviso["ocupados"], aviso["personas_necesarias"]).pack(anchor="e", pady=(7, 3))
        tk.Label(derecha, text=f"{aviso['ocupados']} de {aviso['personas_necesarias']}", font=L().chico,
                 fg=e.GRIS, bg=e.PAPEL).pack(anchor="e")

        medio = tk.Frame(self, bg=e.PAPEL)
        medio.pack(side="left", fill="both", expand=True, pady=12)
        Parrafo(medio, aviso["titulo"], letra=L().h3).pack(fill="x")
        linea = tk.Frame(medio, bg=e.PAPEL)
        linea.pack(fill="x", pady=(3, 0))
        categoria(linea, aviso["categoria"], aviso["nombre_categoria"]).pack(side="left")
        Parrafo(linea, aviso["lugar"], letra=L().chico, color=e.GRIS).pack(side="left", fill="x", expand=True,
                                                                           padx=(10, 0))
        extra = []
        if aviso.get("creador"):
            extra.append(f"Organiza {aviso['creador']}")
        if aviso.get("valor") is not None:
            extra.append(f.texto_valor(aviso["valor"]))
        pie = tk.Frame(medio, bg=e.PAPEL)
        pie.pack(fill="x", pady=(4, 0))
        if extra:
            tk.Label(pie, text=".  ".join(extra), font=L().chico, fg=e.GRIS, bg=e.PAPEL).pack(side="left")
        if aviso.get("es_mio"):
            etiqueta(pie, "Tu aviso", e.TINTA, e.AMARILLO).pack(side="left", padx=(8, 0))
        elif aviso.get("me_uni"):
            etiqueta(pie, "Ya estás dentro").pack(side="left", padx=(8, 0))
        if nota is not None:
            principal, secundario = nota
            caja = tk.Frame(medio, bg=e.SUAVE, padx=10, pady=6)
            caja.fondo_fijo = True
            caja.pack(fill="x", pady=(8, 0))
            tk.Label(caja, text=principal, font=L().chico_negrita, fg=e.TINTA, bg=e.SUAVE, anchor="w").pack(fill="x")
            tk.Label(caja, text=secundario, font=L().chico, fg=e.GRIS, bg=e.SUAVE, anchor="w").pack(fill="x")
            for hijo in caja.winfo_children():
                hijo.fondo_fijo = True

        if al_abrir is not None:
            self._enlazar(self)
            self.bind("<Enter>", lambda ev: pintar_fondo(self, e.SUAVE))
            self.bind("<Leave>", self._salir)

    def _salir(self, evento) -> None:
        x, y = self.winfo_pointerxy()
        if self.winfo_containing(x, y) is not None and str(self.winfo_containing(x, y)).startswith(str(self)):
            return
        pintar_fondo(self, e.PAPEL)

    def _enlazar(self, widget: tk.Misc) -> None:
        widget.bind("<Button-1>", lambda ev: self.abrir(), add="+")
        for hijo in widget.winfo_children():
            self._enlazar(hijo)

    def abrir(self) -> None:
        if self.al_abrir is not None:
            self.al_abrir(self.aviso)


def lista_de_avisos(padre, avisos: list[dict], momento: datetime, al_abrir: Callable | None,
                    notas: Callable[[dict], tuple[str, str]] | None = None) -> list[FilaAviso]:
    """Los avisos uno debajo del otro, separados por una línea."""
    filas = []
    separador(padre).pack(fill="x")
    for aviso in avisos:
        fila = FilaAviso(padre, aviso, momento, al_abrir, nota=notas(aviso) if notas else None)
        fila.pack(fill="x")
        separador(padre).pack(fill="x")
        filas.append(fila)
    return filas


def vacio(padre, encabezado: str, explicacion: str, accion: tuple[str, Callable] | None = None) -> tk.Frame:
    """Cuando no hay nada que mostrar: qué pasa y qué se puede hacer."""
    marco = tk.Frame(padre, bg=e.PAPEL, pady=36)
    titulo(marco, encabezado, 2).pack(fill="x")
    suave(marco, explicacion).pack(fill="x", pady=(4, 0))
    if accion is not None:
        Boton(marco, accion[0], accion[1]).pack(anchor="w", pady=(14, 0))
    return marco
