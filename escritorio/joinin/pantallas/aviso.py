"""
Un aviso por dentro: qué es, cuándo, dónde, quiénes van, el botón para
sumarse (o salirse, o eliminarlo si es tuyo), denunciar y los comentarios.
"""

from __future__ import annotations

import tkinter as tk

from .. import componentes as c
from .. import estilo as e
from .. import formato as f
from ..app import Pantalla

ESTADOS = {
    "cancelado": ("Este aviso se canceló", "Quien lo publicó (o la administración) lo eliminó. El evento ya no se hace."),
    "completo": ("Grupo completo", "Ya están todos: este aviso no recibe más gente."),
    "iniciado": ("El evento ya empezó", "El aviso se cerró a la hora del evento."),
    "vencido": ("Aviso cerrado", "Se cumplió su plazo y ya no recibe más gente."),
}


class PantallaAviso(Pantalla):
    seccion = "avisos"

    def construir(self) -> None:
        self.aviso_id = self.datos["aviso_id"]
        self.aviso: dict | None = None
        self.comentarios: list[dict] = []
        self.momento = f.ahora()
        self.ocupado = False
        arriba = tk.Frame(self.cuerpo, bg=e.PAPEL)
        arriba.pack(fill="x")
        c.Enlace(arriba, "← Volver", self.app.volver, chico=True).pack(side="left")
        self.contenido = tk.Frame(self.cuerpo, bg=e.PAPEL)
        self.contenido.pack(fill="x", pady=(14, 0))
        c.suave(self.contenido, "Cargando el aviso…").pack(fill="x")

    def cargar(self) -> None:
        def fallo(error) -> None:
            self._vaciar()
            c.vacio(self.contenido, "No pudimos abrir este aviso", error.mensaje,
                    ("Volver a los avisos", lambda: self.app.ir_a_seccion("avisos"))).pack(fill="x")

        self.app.pedir("ver_aviso", self.aviso_id, al_terminar=self._pintar, al_fallar=fallo)

    def _vaciar(self) -> None:
        for hijo in self.contenido.winfo_children():
            hijo.destroy()

    # ------------------------------------------------------------------ dibujo

    def _pintar(self, respuesta: dict) -> None:
        self.aviso = a = respuesta["aviso"]
        self.comentarios = respuesta.get("comentarios", [])
        self.momento = f.leer_fecha(respuesta.get("ahora")) or f.ahora()
        self.ocupado = False
        self._vaciar()
        cuerpo = self.contenido
        inicio = f.leer_fecha(a["inicio_evento"])

        c.categoria(cuerpo, a["categoria"], a["nombre_categoria"]).pack(anchor="w")
        c.titulo(cuerpo, a["titulo"], 1).pack(fill="x", pady=(6, 0))
        publicado = f.texto_hace(f.leer_fecha(a["creado_en"]), self.momento)
        c.suave(cuerpo, f"Organiza {a['creador']}. Publicado {publicado}.").pack(fill="x", pady=(2, 0))

        caja = c.Caja(cuerpo)
        caja.pack(fill="x", pady=(18, 0))
        filas = [("Cuándo", f.texto_cuando(inicio, self.momento).capitalize(), None),
                 ("Dónde", a["lugar"], ("Cómo llegar", lambda: self.app.abrir_web(f.url_como_llegar(a))))]
        if a.get("valor") is not None:
            filas.append(("Costo", f.texto_valor(a["valor"]), None))
        if a["abierto"]:
            filas.append(("Aviso", f.texto_tiempo_restante(f.leer_fecha(a["cierra_en"]), self.momento) + ".", None))
        for i, (nombre, valor, enlace) in enumerate(filas):
            c.fila_dato(caja, nombre, valor, enlace).pack(fill="x", pady=(0 if i == 0 else 8, 0))

        if a.get("descripcion"):
            c.titulo(cuerpo, "Detalles", 2).pack(fill="x", pady=(24, 0))
            c.Parrafo(cuerpo, a["descripcion"]).pack(fill="x", pady=(4, 0))

        self._pintar_quienes(cuerpo)
        self._pintar_acciones(cuerpo)
        self._pintar_comentarios(cuerpo)

    def _pintar_quienes(self, cuerpo: tk.Frame) -> None:
        a = self.aviso
        cabeza = tk.Frame(cuerpo, bg=e.PAPEL)
        cabeza.pack(fill="x", pady=(26, 0))
        tk.Label(cabeza, text="Quiénes van", font=e.LETRAS.h2, fg=e.TINTA, bg=e.PAPEL).pack(side="left")
        if a["cupos_libres"] > 0 and not a.get("cancelado"):
            c.marcado(cabeza, f.texto_faltan(a["cupos_libres"])).pack(side="right", pady=(4, 0))
        tk.Label(cabeza, text=f"{a['ocupados']} de {a['personas_necesarias']}", font=e.LETRAS.chico, fg=e.GRIS,
                 bg=e.PAPEL).pack(side="right", padx=(0, 10), pady=(6, 0))

        lista = tk.Frame(cuerpo, bg=e.PAPEL)
        lista.pack(fill="x", pady=(8, 0))
        lineas: list[tuple[str, bool]] = [(f"{a['creador']}, organiza", True)]
        amigos = max(a["personas_actuales"] - 1, 0)
        if amigos:
            nombre = (a["creador"] or "").split()[0] if a.get("creador") else "quien organiza"
            lineas.append((f"{amigos} persona{'s' if amigos != 1 else ''} que viene{'n' if amigos != 1 else ''} "
                           f"con {nombre}", True))
        for persona in a.get("inscritos", []):
            tu = " (tú)" if persona == self.app.nombre and a.get("me_uni") else ""
            lineas.append((persona + tu, True))
        libres = max(a["cupos_libres"], 0)
        if libres and not a.get("cancelado"):
            lineas.append(("1 lugar libre" if libres == 1 else f"{libres} lugares libres", False))
        for texto, lleno in lineas:
            fila = tk.Frame(lista, bg=e.PAPEL)
            fila.pack(fill="x", pady=2)
            tam = e.px(12)
            punto = tk.Canvas(fila, width=tam, height=tam, bg=e.PAPEL, highlightthickness=0)
            punto.create_oval(1, 1, tam - 1, tam - 1, fill=e.VERDE if lleno else e.RESALTE,
                              outline=e.VERDE if lleno else "#C9A600")
            punto.pack(side="left", padx=(0, 10))
            tk.Label(fila, text=texto, font=e.LETRAS.texto, fg=e.TINTA if lleno else e.GRIS,
                     bg=e.PAPEL).pack(side="left")

    def _pintar_acciones(self, cuerpo: tk.Frame) -> None:
        a = self.aviso
        estado = a.get("estado")
        if estado in ESTADOS and not a.get("es_mio"):
            principal, secundario = ESTADOS[estado]
            caja = c.Caja(cuerpo, color=e.ROJO_SUAVE if estado == "cancelado" else e.SUAVE)
            caja.pack(fill="x", pady=(20, 0))
            tk.Label(caja, text=principal, font=e.LETRAS.texto_negrita, bg=caja["bg"], fg=e.TINTA,
                     anchor="w").pack(fill="x")
            c.Parrafo(caja, secundario, letra=e.LETRAS.chico, color=e.GRIS).pack(fill="x")

        fila = tk.Frame(cuerpo, bg=e.PAPEL)
        fila.pack(fill="x", pady=(20, 0))
        if a.get("es_mio"):
            if not a.get("cancelado"):
                c.Parrafo(cuerpo, "Este aviso es tuyo. Lo verás en tu buzón aunque se llene.", letra=e.LETRAS.chico,
                          color=e.GRIS).pack(fill="x", before=fila, pady=(20, 0))
                c.Boton(fila, "Copiar invitación", self.invitar, estilo="secundario").pack(side="left")
                c.Boton(fila, "Eliminar aviso", self.eliminar, estilo="peligro").pack(side="left", padx=(10, 0))
        elif a.get("me_uni"):
            c.etiqueta(fila, "Ya estás dentro").pack(side="left", padx=(0, 12))
            if not a.get("cancelado"):
                c.Boton(fila, "Salirme", self.salirse, estilo="secundario").pack(side="left")
                c.Boton(fila, "Copiar invitación", self.invitar, estilo="secundario").pack(side="left", padx=(10, 0))
        elif a["abierto"]:
            self.boton_sumarme = c.Boton(fila, "Me sumo", self.unirse, estilo="destacado", alto=42,
                                         letra=e.LETRAS.texto_negrita, ancho=150)
            self.boton_sumarme.pack(side="left")
            c.Boton(fila, "Copiar invitación", self.invitar, estilo="secundario", alto=42).pack(side="left",
                                                                                               padx=(10, 0))
        if not a.get("es_mio") and not a.get("cancelado"):
            c.Enlace(fila, "Denunciar este aviso", self.denunciar, chico=True, color=e.GRIS).pack(side="right")

    def _pintar_comentarios(self, cuerpo: tk.Frame) -> None:
        c.separador(cuerpo).pack(fill="x", pady=(30, 0))
        n = len(self.comentarios)
        c.titulo(cuerpo, f"Comentarios ({n})" if n else "Comentarios", 2).pack(fill="x", pady=(20, 0))
        if not self.comentarios:
            c.suave(cuerpo, "Todavía no hay comentarios. Pregunta lo que necesites saber.").pack(fill="x",
                                                                                                 pady=(4, 0))
        for comentario in self.comentarios:
            bloque = tk.Frame(cuerpo, bg=e.PAPEL)
            bloque.pack(fill="x", pady=(12, 0))
            cabeza = tk.Frame(bloque, bg=e.PAPEL)
            cabeza.pack(fill="x")
            nombre = comentario["nombre"]
            if comentario.get("de_quien_organiza") and self.aviso.get("creador"):
                nombre = self.aviso["creador"]
            tk.Label(cabeza, text=nombre, font=e.LETRAS.texto_negrita, fg=e.TINTA, bg=e.PAPEL).pack(side="left")
            if comentario.get("de_quien_organiza"):
                c.etiqueta(cabeza, "organiza").pack(side="left", padx=(8, 0))
            momento = f.leer_fecha(comentario.get("momento"))
            if momento is not None:
                tk.Label(cabeza, text=f.texto_hace(momento, self.momento), font=e.LETRAS.chico, fg=e.GRIS,
                         bg=e.PAPEL).pack(side="left", padx=(8, 0))
            if comentario.get("es_mio") or self.app.es_admin:
                c.Enlace(cabeza, "Borrar", lambda i=comentario["id"]: self.borrar_comentario(i), chico=True,
                         color=e.GRIS).pack(side="right")
            c.Parrafo(bloque, comentario["texto"]).pack(fill="x", pady=(2, 0))

        largo = self.app.config.get("largo_max_comentario", 200)
        tk.Label(cuerpo, text="Escribe un comentario", font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL,
                 anchor="w").pack(fill="x", pady=(20, 5))
        self.campo_comentario = c.AreaTexto(cuerpo, lineas=3, largo_max=largo)
        self.campo_comentario.pack(fill="x")
        pie = tk.Frame(cuerpo, bg=e.PAPEL)
        pie.pack(fill="x", pady=(8, 0))
        c.suave(pie, f"Máximo {largo} caracteres. Se ve con tu nombre.", chico=True).pack(side="left")
        c.Boton(pie, "Comentar", self.comentar).pack(side="right")

    # ------------------------------------------------------------------ acciones

    def _hecho(self, mensaje: str):
        def listo(respuesta) -> None:
            self.ocupado = False
            self.app.avisar(mensaje)
            self.cargar()

        return listo

    def _fallo(self, error) -> None:
        self.ocupado = False
        self.app.avisar(error.mensaje, error=True)
        self.cargar()

    def unirse(self) -> None:
        if self.ocupado:
            return
        self.ocupado = True
        self.boton_sumarme.configurar(texto="Sumándote…", activo=False)
        cuando = f.texto_cuando(f.leer_fecha(self.aviso["inicio_evento"]), self.momento)
        self.app.pedir("unirse", self.aviso_id, al_terminar=self._hecho(f"¡Listo! Te esperan {cuando}."),
                       al_fallar=self._fallo)

    def salirse(self) -> None:
        if self.ocupado or not self.app.confirmar(
                "Salirte del aviso", "Tu lugar queda libre para otra persona.\n\n¿Te sales de este aviso?"):
            return
        self.ocupado = True
        self.app.pedir("salirse", self.aviso_id, al_terminar=self._hecho("Te saliste. Tu lugar quedó libre."),
                       al_fallar=self._fallo)

    def eliminar(self) -> None:
        if self.ocupado or not self.app.confirmar(
                "Eliminar aviso", "El aviso sale de la lista. A quienes se sumaron les aparecerá como cancelado."
                                  "\n\n¿Eliminarlo?"):
            return
        self.ocupado = True
        self.app.pedir("eliminar", self.aviso_id, al_terminar=self._hecho("Eliminaste el aviso."),
                       al_fallar=self._fallo)

    def invitar(self) -> None:
        texto = f.texto_para_compartir(self.aviso, self.momento, self.app.enlace_descarga())
        self.app.copiar(texto, "Copiamos la invitación. Pégala en WhatsApp o donde quieras.")

    def comentar(self) -> None:
        texto = self.campo_comentario.valor.strip()
        if not texto or self.ocupado:
            if not texto:
                self.app.avisar("Escribe algo antes de comentar.", error=True)
            return
        self.ocupado = True

        def fallo(error) -> None:
            self.ocupado = False
            self.app.avisar(error.mensaje, error=True)

        self.app.pedir("comentar", self.aviso_id, texto, al_terminar=self._hecho("Comentario publicado."),
                       al_fallar=fallo)

    def borrar_comentario(self, comentario_id: int) -> None:
        if not self.app.confirmar("Borrar comentario", "¿Borrar este comentario?"):
            return
        self.app.pedir("borrar_comentario", comentario_id, al_terminar=self._hecho("Comentario borrado."),
                       al_fallar=self._fallo)

    def denunciar(self) -> None:
        VentanaDenuncia(self)


class VentanaDenuncia(tk.Toplevel):
    """Elegir por qué se denuncia el aviso, y un comentario opcional."""

    def __init__(self, pantalla: PantallaAviso):
        app = pantalla.app
        super().__init__(app.raiz, bg=e.PAPEL, padx=26, pady=22)
        self.pantalla = pantalla
        self.title("Denunciar aviso")
        self.transient(app.raiz)
        self.resizable(False, False)
        motivos = app.config.get("motivos_denuncia") or [{"clave": "otro", "nombre": "Otro motivo"}]
        tk.Label(self, text="¿Qué pasa con este aviso?", font=e.LETRAS.h2, bg=e.PAPEL, fg=e.TINTA).pack(anchor="w")
        tk.Label(self, text="La administración lo revisa. Quien lo publicó no sabe quién lo denunció.",
                 font=e.LETRAS.chico, bg=e.PAPEL, fg=e.GRIS).pack(anchor="w", pady=(2, 12))
        self.motivo = tk.StringVar(self, value=motivos[0]["clave"])
        for m in motivos:
            tk.Radiobutton(self, text=m["nombre"], value=m["clave"], variable=self.motivo, bg=e.PAPEL, fg=e.TINTA,
                           activebackground=e.PAPEL, selectcolor=e.BLANCO, font=e.LETRAS.texto, anchor="w",
                           highlightthickness=0).pack(fill="x")
        tk.Label(self, text="Cuéntanos más (opcional)", font=e.LETRAS.chico_negrita, bg=e.PAPEL, fg=e.TINTA,
                 anchor="w").pack(fill="x", pady=(14, 5))
        self.comentario = c.AreaTexto(self, lineas=3, largo_max=app.config.get("largo_max_denuncia", 300))
        self.comentario.configure(width=e.px(380))
        self.comentario.pack(fill="x")
        botones = tk.Frame(self, bg=e.PAPEL)
        botones.pack(fill="x", pady=(16, 0))
        self.enviar = c.Boton(botones, "Enviar denuncia", self._enviar)
        self.enviar.pack(side="right")
        c.Boton(botones, "Cancelar", self.destroy, estilo="secundario").pack(side="right", padx=(0, 10))
        self.grab_set()

    def _enviar(self) -> None:
        self.enviar.configurar(texto="Enviando…", activo=False)
        app = self.pantalla.app

        def listo(respuesta) -> None:
            self.destroy()
            app.avisar("Gracias. La administración va a revisar el aviso.")

        def fallo(error) -> None:
            self.enviar.configurar(texto="Enviar denuncia", activo=True)
            app.avisar(error.mensaje, error=True)

        app.pedir("denunciar", self.pantalla.aviso_id, self.motivo.get(), self.comentario.valor.strip(),
                  al_terminar=listo, al_fallar=fallo)
