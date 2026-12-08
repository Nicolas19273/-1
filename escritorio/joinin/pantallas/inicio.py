"""La pantalla mientras el programa se conecta con el servidor."""

from __future__ import annotations

import tkinter as tk

from .. import componentes as c
from .. import estilo as e
from ..app import Pantalla


def portada(padre, texto: str, al_tocar_ficha=None) -> tk.Frame:
    """La ficha, el nombre grande y una frase: arriba del ingreso."""
    marco = tk.Frame(padre, bg=e.PAPEL)
    ficha = c.Ficha(marco, 58)
    ficha.pack(anchor="w")
    if al_tocar_ficha is not None:
        ficha.bind("<Button-1>", al_tocar_ficha)
    marco.ficha = ficha
    c.titulo(marco, "Join In", 0).pack(fill="x", pady=(14, 0))
    c.Parrafo(marco, texto, color=e.GRIS).pack(fill="x", pady=(6, 0))
    return marco


class PantallaConectando(Pantalla):
    con_encabezado = False
    ancho_columna = 460

    def construir(self) -> None:
        tk.Frame(self.cuerpo, height=70, bg=e.PAPEL).pack()
        portada(self.cuerpo, "Para encontrar a los que faltan: en la pichanga, en el grupo de estudio o en la "
                             "salida del sábado.").pack(fill="x")
        self.estado = c.Parrafo(self.cuerpo, "Conectando con Join In…", letra=e.LETRAS.texto_negrita)
        self.estado.pack(fill="x", pady=(34, 0))
        self.detalle = c.suave(self.cuerpo, "La primera vez del día puede tardar hasta un minuto: el servidor "
                                            "estaba durmiendo.", chico=True)
        self.detalle.pack(fill="x", pady=(4, 0))
        self.reintentar = c.Boton(self.cuerpo, "Reintentar", self.cargar)

    def cargar(self) -> None:
        self.reintentar.pack_forget()
        self.estado.configure(text="Conectando con Join In…", fg=e.TINTA)
        self.app.pedir("configuracion", al_terminar=self._configuracion, al_fallar=self._fallo)

    def _configuracion(self, respuesta: dict) -> None:
        self.app.config = respuesta
        self.app.pedir("yo", al_terminar=self._yo, al_fallar=self._fallo)

    def _yo(self, respuesta: dict) -> None:
        self.app.es_admin = bool(respuesta.get("es_admin"))
        if respuesta.get("ingresado"):
            self.app.ingreso_listo(respuesta.get("nombre") or "", self.app.es_admin)
        else:
            from .ingreso import PantallaIngreso

            self.app.empezar_en(PantallaIngreso)

    def _fallo(self, error) -> None:
        self.estado.configure(text=error.mensaje, fg=e.ROJO)
        self.reintentar.pack(anchor="w", pady=(16, 0))
