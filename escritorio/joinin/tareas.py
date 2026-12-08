"""
Tareas en segundo plano.

Tkinter solo se puede tocar desde el hilo principal, y un pedido al servidor
puede tardar (Render despierta en hasta un minuto). Por eso cada pedido corre
en otro hilo y su resultado vuelve por una cola que la ventana revisa cada
40 milisegundos: la ventana nunca se congela.
"""

from __future__ import annotations

import queue
import threading
import traceback
import tkinter as tk
from typing import Any, Callable


class Tareas:
    INTERVALO_MS = 40

    def __init__(self, raiz: tk.Misc):
        self.raiz = raiz
        self.cola: queue.Queue = queue.Queue()
        self.pendientes = 0
        self._id = None
        self._revisar()
        raiz.bind("<Destroy>", self._detener, add="+")

    def _detener(self, evento) -> None:
        if evento.widget is self.raiz and self._id is not None:
            try:
                self.raiz.after_cancel(self._id)
            except tk.TclError:
                pass
            self._id = None

    def lanzar(self, funcion: Callable[[], Any], al_terminar: Callable[[Any], None] | None = None,
               al_fallar: Callable[[Exception], None] | None = None) -> None:
        self.pendientes += 1

        def trabajo() -> None:
            try:
                resultado = funcion()
            except Exception as error:  # se entrega en el hilo principal
                self.cola.put((al_fallar, error, True))
            else:
                self.cola.put((al_terminar, resultado, False))

        threading.Thread(target=trabajo, daemon=True).start()

    def _revisar(self) -> None:
        try:
            while True:
                funcion, valor, fallo = self.cola.get_nowait()
                self.pendientes -= 1
                if funcion is None:
                    if fallo:
                        traceback.print_exception(valor)
                    continue
                try:
                    funcion(valor)
                except tk.TclError:
                    pass  # la pantalla se cerró mientras se esperaba la respuesta
                except Exception:
                    traceback.print_exc()
        except queue.Empty:
            pass
        try:
            self._id = self.raiz.after(self.INTERVALO_MS, self._revisar)
        except tk.TclError:
            self._id = None  # la ventana se cerró
