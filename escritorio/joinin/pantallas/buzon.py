"""Mi buzón: los avisos a los que me sumé y los que publiqué, con cómo van."""

from __future__ import annotations

import tkinter as tk

from .. import componentes as c
from .. import estilo as e
from .. import formato as f
from ..app import Pantalla

ME_UNI, ORGANIZO = "me_uni", "organizo"


class PantallaBuzon(Pantalla):
    seccion = "buzon"

    def construir(self) -> None:
        self.pestana = self.datos.get("pestana", ME_UNI)
        self.me_uni: list[dict] = []
        self.organizo: list[dict] = []
        self.momento = f.ahora()
        c.titulo(self.cuerpo, "Mi buzón", 1).pack(fill="x")
        c.suave(self.cuerpo, "Los avisos a los que te sumaste y los que publicaste, aunque ya no estén en la lista. "
                             "Se quedan aquí hasta un poco después del evento.").pack(fill="x", pady=(4, 0))
        self.pestanas = tk.Frame(self.cuerpo, bg=e.PAPEL)
        self.pestanas.pack(fill="x", pady=(18, 16))
        self.lista = tk.Frame(self.cuerpo, bg=e.PAPEL)
        self.lista.pack(fill="x")
        c.suave(self.lista, "Cargando…").pack(fill="x")

    def cargar(self) -> None:
        def fallo(error) -> None:
            self._vaciar()
            c.vacio(self.lista, "No pudimos abrir tu buzón", error.mensaje, ("Reintentar", self.cargar)).pack(fill="x")

        self.app.pedir("buzon", al_terminar=self._pintar, al_fallar=fallo)

    def _vaciar(self) -> None:
        for hijo in self.lista.winfo_children():
            hijo.destroy()

    def _pintar(self, respuesta: dict) -> None:
        self.me_uni = respuesta.get("me_uni", [])
        self.organizo = respuesta.get("organizo", [])
        self.momento = f.leer_fecha(respuesta.get("ahora")) or f.ahora()
        self._pintar_pestanas()
        self._pintar_lista()

    def _pintar_pestanas(self) -> None:
        for hijo in self.pestanas.winfo_children():
            hijo.destroy()
        for clave, texto in ((ME_UNI, f"Me sumé ({len(self.me_uni)})"), (ORGANIZO, f"Organizo ({len(self.organizo)})")):
            c.Opcion(self.pestanas, texto, clave == self.pestana, lambda k=clave: self.cambiar(k)).pack(
                side="left", padx=(0, 6))

    def cambiar(self, pestana: str) -> None:
        self.pestana = pestana
        self.datos["pestana"] = pestana
        self._pintar_pestanas()
        self._pintar_lista()

    def _pintar_lista(self) -> None:
        self._vaciar()
        avisos = self.me_uni if self.pestana == ME_UNI else self.organizo
        if not avisos:
            if self.pestana == ME_UNI:
                c.vacio(self.lista, "Todavía no te sumas a nada",
                        "Mira los avisos abiertos: cuando te sumes a uno, aparece aquí con la hora y el lugar.",
                        ("Ver los avisos", lambda: self.app.ir_a_seccion("avisos"))).pack(fill="x")
            else:
                c.vacio(self.lista, "No has publicado avisos",
                        "Publica lo que te falta y aquí verás cómo se va llenando.",
                        ("Publicar un aviso", lambda: self.app.ir_a_seccion("crear"))).pack(fill="x")
            return
        c.lista_de_avisos(self.lista, avisos, self.momento, self.abrir,
                          notas=lambda a: f.estado_en_buzon(a, self.momento))

    def abrir(self, aviso: dict) -> None:
        from .aviso import PantallaAviso

        self.app.ir(PantallaAviso, aviso_id=aviso["id"])
