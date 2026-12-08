"""La lista de avisos abiertos, con filtro por categoría."""

from __future__ import annotations

import tkinter as tk

from .. import componentes as c
from .. import estilo as e
from .. import formato as f
from ..app import Pantalla

SEGUNDOS_ENTRE_RECARGAS = 60


def saludo(nombre: str, momento) -> str:
    hora = momento.hour
    parte = "Buenos días" if 5 <= hora < 12 else "Buenas tardes" if 12 <= hora < 20 else "Buenas noches"
    primero = nombre.split()[0] if nombre else ""
    return f"{parte}, {primero}" if primero else parte


class PantallaTablero(Pantalla):
    seccion = "avisos"

    def construir(self) -> None:
        self.avisos: list[dict] = []
        self.categoria = None  # None = todas
        self.momento = f.ahora()
        self.cargado = False
        self.saludo = c.titulo(self.cuerpo, saludo(self.app.nombre, self.momento), 1)
        self.saludo.pack(fill="x")
        fila = tk.Frame(self.cuerpo, bg=e.PAPEL)
        fila.pack(fill="x", pady=(4, 0))
        self.resumen = c.suave(fila, "Buscando avisos…")
        self.resumen.pack(side="left", fill="x", expand=True)
        c.Enlace(fila, "Actualizar", self.cargar, chico=True).pack(side="right", anchor="n", pady=(3, 0))
        self.filtros = c.Flujo(self.cuerpo, espacio_x=6, espacio_y=6)
        self.filtros.pack(fill="x", pady=(18, 16))
        self.lista = tk.Frame(self.cuerpo, bg=e.PAPEL)
        self.lista.pack(fill="x")
        self._recarga = self.after(SEGUNDOS_ENTRE_RECARGAS * 1000, self._recargar_solo)

    def destroy(self) -> None:
        try:
            self.after_cancel(self._recarga)
        except (tk.TclError, AttributeError):
            pass
        super().destroy()

    def _recargar_solo(self) -> None:
        self.cargar(silencioso=True)
        self._recarga = self.after(SEGUNDOS_ENTRE_RECARGAS * 1000, self._recargar_solo)

    def cargar(self, silencioso: bool = False) -> None:
        def fallo(error) -> None:
            if silencioso and self.cargado:
                return
            self.resumen.configure(text=error.mensaje, fg=e.ROJO)
            self._vaciar_lista()
            c.Boton(self.lista, "Reintentar", self.cargar).pack(anchor="w", pady=(8, 0))

        self.app.pedir("tablero", al_terminar=self._pintar, al_fallar=fallo)

    def _vaciar_lista(self) -> None:
        for hijo in self.lista.winfo_children():
            hijo.destroy()

    def _pintar(self, respuesta: dict) -> None:
        self.cargado = True
        self.avisos = respuesta.get("avisos", [])
        self.momento = f.leer_fecha(respuesta.get("ahora")) or f.ahora()
        self.saludo.configure(text=saludo(self.app.nombre, self.momento))
        n = len(self.avisos)
        if n == 0:
            self.resumen.configure(text="Ahora no hay avisos abiertos.", fg=e.GRIS)
        elif n == 1:
            self.resumen.configure(text="Hay 1 aviso abierto. Haz clic en él para ver de qué se trata y sumarte.",
                                   fg=e.GRIS)
        else:
            self.resumen.configure(text=f"Hay {n} avisos abiertos. Haz clic en uno para ver de qué se trata y "
                                        "sumarte.", fg=e.GRIS)
        if self.categoria and not any(a["categoria"] == self.categoria for a in self.avisos):
            self.categoria = None
        self._pintar_filtros()
        self._pintar_lista()

    def _pintar_filtros(self) -> None:
        self.filtros.vaciar()
        if not self.avisos:
            return
        cuenta: dict[str, int] = {}
        for aviso in self.avisos:
            cuenta[aviso["categoria"]] = cuenta.get(aviso["categoria"], 0) + 1
        opciones = [(None, f"Todos ({len(self.avisos)})")]
        for cat in self.app.config.get("categorias", []):
            if cuenta.get(cat["clave"]):
                opciones.append((cat["clave"], f"{cat['nombre']} ({cuenta[cat['clave']]})"))
        for clave, texto in opciones:
            self.filtros.agregar(c.Opcion(self.filtros, texto, clave == self.categoria,
                                          lambda k=clave: self.elegir(k)))

    def elegir(self, categoria) -> None:
        self.categoria = categoria
        self._pintar_filtros()
        self._pintar_lista()

    def _pintar_lista(self) -> None:
        self._vaciar_lista()
        avisos = [a for a in self.avisos if self.categoria in (None, a["categoria"])]
        if not avisos:
            c.vacio(self.lista, "No hay avisos abiertos",
                    "Sé el primero: publica lo que te falta y deja que el resto se sume.",
                    ("Publicar un aviso", lambda: self.app.ir_a_seccion("crear"))).pack(fill="x")
            return
        c.lista_de_avisos(self.lista, avisos, self.momento, self.abrir)

    def abrir(self, aviso: dict) -> None:
        from .aviso import PantallaAviso

        self.app.ir(PantallaAviso, aviso_id=aviso["id"])
