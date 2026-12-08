"""
Ingreso con el correo institucional, en tres pasos:
correo, código que llega por correo y (solo la primera vez) el nombre.
"""

from __future__ import annotations

import tkinter as tk

from .. import componentes as c
from .. import estilo as e
from ..app import Pantalla, ToquesSecretos
from .inicio import portada

CORREO, CODIGO, NOMBRE = "correo", "codigo", "nombre"


class PantallaIngreso(Pantalla):
    con_encabezado = False
    ancho_columna = 460

    def construir(self) -> None:
        self.paso = CORREO
        self.correo = ""
        self.ocupado = False
        tk.Frame(self.cuerpo, height=40, bg=e.PAPEL).pack()
        # Cinco clics seguidos en la ficha «+1» abren la administración (sin mostrarlo en ningún lado).
        self.secreto = ToquesSecretos(self.app.ir_a_admin)
        self.portada = portada(self.cuerpo, "¿Les falta uno para la pichanga? ¿Buscas con quién repasar Cálculo? "
                                            "Publícalo y que se sume quien quiera. Solo para estudiantes de la "
                                            "ULagos.", al_tocar_ficha=self.secreto.tocar)
        self.portada.pack(fill="x")
        self.caja = tk.Frame(self.cuerpo, bg=e.PAPEL, highlightthickness=1, highlightbackground=e.LINEA,
                             highlightcolor=e.LINEA,
                             padx=24, pady=20)
        self.caja.pack(fill="x", pady=(28, 0))
        self.pie = c.suave(self.cuerpo, "Un correo, un computador: después de esta vez entras directo, sin código.",
                           chico=True)
        self.pie.pack(fill="x", pady=(12, 0))
        self.pintar()

    # ------------------------------------------------------------------ pasos

    def pintar(self, error: str = "", nota: str = "") -> None:
        for hijo in self.caja.winfo_children():
            hijo.destroy()
        largo = self.app.config.get("largo_codigo", 6)
        if self.paso == CORREO:
            c.titulo(self.caja, "Entra con tu correo de la U", 2).pack(fill="x")
            c.suave(self.caja, f"Te mandamos un código de {largo} números. No necesitas contraseña.").pack(
                fill="x", pady=(4, 14))
            self._rotulo("Correo institucional")
            self.campo = c.Campo(self.caja, f"nombre@{self.app.config.get('dominio', 'alumnos.ulagos.cl')}",
                                 al_enter=self.enviar_codigo)
            self.campo.pack(fill="x")
            if self.correo:
                self.campo.poner(self.correo)
            self.boton = c.Boton(self.caja, "Enviarme el código", self.enviar_codigo)
        elif self.paso == CODIGO:
            c.titulo(self.caja, "Revisa tu correo", 2).pack(fill="x")
            c.suave(self.caja, f"Mandamos un código a {self.correo}. Vence en 10 minutos. Si no lo ves, "
                               "busca en la carpeta de spam.").pack(fill="x", pady=(4, 14))
            self._rotulo("Código")
            self.campo = c.Campo(self.caja, "123456", largo_max=largo, al_enter=self.verificar)
            self.campo.pack(fill="x")
            self.boton = c.Boton(self.caja, "Entrar", self.verificar)
        else:
            c.titulo(self.caja, "¿Cómo te llamas?", 2).pack(fill="x")
            c.suave(self.caja, "Es el nombre que verán los demás cuando te sumes a algo o comentes. "
                               "Tu correo no lo ve nadie.").pack(fill="x", pady=(4, 14))
            self._rotulo("Nombre y apellido")
            largo_nombre = (self.app.config.get("largo_nombre") or [2, 40])[1]
            self.campo = c.Campo(self.caja, "Ej: Camila Rojas", largo_max=largo_nombre, al_enter=self.registrar)
            self.campo.pack(fill="x")
            self.boton = c.Boton(self.caja, "Listo, entrar", self.registrar)
        self.boton.pack(fill="x", pady=(14, 0))
        if nota:
            c.Parrafo(self.caja, nota, letra=e.LETRAS.chico_negrita, color=e.VERDE).pack(fill="x", pady=(10, 0))
        self.error = c.Parrafo(self.caja, error, letra=e.LETRAS.chico, color=e.ROJO)
        if error:
            self.error.pack(fill="x", pady=(10, 0))
        if self.paso == CODIGO:
            otros = tk.Frame(self.caja, bg=e.PAPEL)
            otros.pack(fill="x", pady=(14, 0))
            c.Enlace(otros, "Cambiar el correo", self.cambiar_correo, chico=True).pack(side="left")
            c.Enlace(otros, "Mandar otro código", self.enviar_codigo, chico=True).pack(side="left", padx=(16, 0))
        self.after_idle(self.campo.enfocar)

    def _rotulo(self, texto: str) -> None:
        tk.Label(self.caja, text=texto, font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL,
                 anchor="w").pack(fill="x", pady=(0, 5))

    def _esperando(self, texto: str) -> None:
        self.ocupado = True
        self.boton.configurar(texto=texto, activo=False)

    def _fallo(self, error) -> None:
        self.ocupado = False
        self.pintar(error=error.mensaje)

    # ------------------------------------------------------------------ acciones

    def enviar_codigo(self) -> None:
        if self.ocupado:
            return
        if self.paso == CORREO:
            self.correo = self.campo.valor.strip().lower()
        if not self.correo:
            self.pintar(error="Escribe tu correo institucional.")
            return
        self._esperando("Enviando…")
        self.app.pedir("pedir_codigo", self.correo, al_terminar=self._codigo_enviado, al_fallar=self._fallo)

    def _codigo_enviado(self, respuesta: dict) -> None:
        self.ocupado = False
        self.correo = respuesta.get("correo") or self.correo
        self.paso = CODIGO
        nota = ""
        if respuesta.get("codigo_prueba"):
            nota = f"Modo de prueba (el servidor no envía correos): tu código es {respuesta['codigo_prueba']}."
        self.pintar(nota=nota)

    def cambiar_correo(self) -> None:
        self.paso = CORREO
        self.pintar()

    def verificar(self) -> None:
        if self.ocupado:
            return
        codigo = self.campo.valor.strip()
        if not codigo:
            self.pintar(error="Escribe el código que te llegó.")
            return
        self._esperando("Revisando…")
        self.app.pedir("verificar_codigo", self.correo, codigo, al_terminar=self._verificado, al_fallar=self._fallo)

    def _verificado(self, respuesta: dict) -> None:
        self.ocupado = False
        if respuesta.get("necesita_nombre"):
            self.paso = NOMBRE
            self.pintar()
            return
        self._entrar(respuesta)

    def registrar(self) -> None:
        if self.ocupado:
            return
        nombre = " ".join(self.campo.valor.split())
        if not nombre:
            self.pintar(error="Escribe tu nombre.")
            return
        self._esperando("Guardando…")
        self.app.pedir("registrar", self.correo, nombre, al_terminar=self._entrar, al_fallar=self._fallo)

    def _entrar(self, respuesta: dict) -> None:
        nombre = respuesta.get("nombre") or ""

        def con_admin(yo: dict) -> None:
            self.app.ingreso_listo(nombre, bool(yo.get("es_admin")))

        self.app.pedir("yo", al_terminar=con_admin, al_fallar=lambda err: self.app.ingreso_listo(nombre))
