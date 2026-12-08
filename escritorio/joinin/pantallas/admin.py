"""
La administración: se abre con cinco clics seguidos sobre el logo «+1» y
pide la clave que vive en el servidor (variable CLAVE_ADMIN de Render).
Secciones: resumen, denuncias, palabras del filtro, bloqueados, todos los
avisos y correos en uso.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import simpledialog

from .. import componentes as c
from .. import estilo as e
from .. import formato as f
from ..app import Pantalla

SECCIONES = (
    ("resumen", "Resumen"),
    ("denuncias", "Denuncias"),
    ("palabras", "Palabras del filtro"),
    ("bloqueados", "Bloqueados"),
    ("avisos", "Todos los avisos"),
    ("correos", "Correos en uso"),
)

CIFRAS = (
    ("abiertos", "avisos abiertos ahora"),
    ("publicados_7d", "avisos publicados en 7 días"),
    ("unidos_7d", "personas que se sumaron en 7 días"),
    ("denuncias_pendientes", "avisos con denuncias por revisar"),
    ("bloqueos_7d", "textos bloqueados por el filtro en 7 días"),
    ("cancelados_7d", "avisos cancelados en 7 días"),
    ("estudiantes", "estudiantes registrados"),
    ("avisos_total", "avisos desde el comienzo"),
    ("reglas", "reglas propias del filtro"),
)

FILTROS_AVISOS = (("todos", "Todos"), ("abiertos", "Abiertos"), ("completos", "Completos"),
                  ("cerrados", "Cerrados"), ("cancelados", "Cancelados"))


def estado_admin(aviso: dict) -> str:
    if aviso.get("cancelado"):
        return "cancelados"
    if aviso.get("abierto"):
        return "abiertos"
    if aviso.get("estado") == "completo":
        return "completos"
    return "cerrados"


class PantallaClaveAdmin(Pantalla):
    ancho_columna = 460

    def construir(self) -> None:
        self.ocupado = False
        c.Enlace(self.cuerpo, "← Volver", self.app.volver, chico=True).pack(anchor="w")
        c.titulo(self.cuerpo, "Administración", 1).pack(fill="x", pady=(10, 0))
        c.suave(self.cuerpo, "Solo para quien administra Join In. Escribe la clave de administración.").pack(
            fill="x", pady=(4, 18))
        tk.Label(self.cuerpo, text="Clave", font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL, anchor="w").pack(
            fill="x", pady=(0, 5))
        self.campo = c.Campo(self.cuerpo, oculto=True, al_enter=self.entrar)
        self.campo.pack(fill="x")
        self.boton = c.Boton(self.cuerpo, "Entrar", self.entrar)
        self.boton.pack(fill="x", pady=(14, 0))
        self.error = c.Parrafo(self.cuerpo, "", letra=e.LETRAS.chico, color=e.ROJO)
        self.error.pack(fill="x", pady=(10, 0))
        self.after_idle(self.campo.enfocar)

    def cargar(self) -> None:
        def estado(respuesta: dict) -> None:
            if respuesta.get("es_admin"):
                self.app.es_admin = True
                self.app.reemplazar(PantallaAdmin)
            elif not respuesta.get("hay_clave"):
                self.error.configure(text="El servidor todavía no tiene una clave de administración. Agrégala en "
                                          "Render como CLAVE_ADMIN.")

        self.app.pedir("admin_estado", al_terminar=estado, al_fallar=lambda err: None)

    def entrar(self) -> None:
        clave = self.campo.valor
        if self.ocupado:
            return
        if not clave:
            self.error.configure(text="Escribe la clave.")
            return
        self.ocupado = True
        self.boton.configurar(texto="Revisando…", activo=False)

        def listo(respuesta: dict) -> None:
            self.app.es_admin = True
            self.app.reemplazar(PantallaAdmin)

        def fallo(error) -> None:
            self.ocupado = False
            self.boton.configurar(texto="Entrar", activo=True)
            self.campo.poner("")
            self.error.configure(text=error.mensaje)

        self.app.pedir("admin_entrar", clave, al_terminar=listo, al_fallar=fallo)


class PantallaAdmin(Pantalla):
    ancho_columna = 900

    def construir(self) -> None:
        self.seccion_admin = self.datos.get("seccion", "resumen")
        self.filtro_avisos = "todos"
        cabeza = tk.Frame(self.cuerpo, bg=e.PAPEL)
        cabeza.pack(fill="x")
        tk.Label(cabeza, text="Administración", font=e.LETRAS.h1, fg=e.TINTA, bg=e.PAPEL).pack(side="left")
        c.Enlace(cabeza, "Salir de la administración", self.salir, chico=True, color=e.GRIS).pack(side="right",
                                                                                                  pady=(12, 0))
        self.menu = c.Flujo(self.cuerpo, espacio_x=6, espacio_y=6)
        self.menu.pack(fill="x", pady=(14, 6))
        self._pintar_menu()
        c.separador(self.cuerpo).pack(fill="x", pady=(8, 0))
        self.zona = tk.Frame(self.cuerpo, bg=e.PAPEL)
        self.zona.pack(fill="x", pady=(18, 0))

    def _pintar_menu(self) -> None:
        self.menu.vaciar()
        for clave, texto in SECCIONES:
            self.menu.agregar(c.Opcion(self.menu, texto, clave == self.seccion_admin, lambda k=clave: self.ir_a(k)))

    def ir_a(self, seccion: str) -> None:
        self.seccion_admin = seccion
        self.datos["seccion"] = seccion
        self._pintar_menu()
        self.cargar()

    def _vaciar(self, texto: str = "Cargando…") -> None:
        for hijo in self.zona.winfo_children():
            hijo.destroy()
        if texto:
            c.suave(self.zona, texto).pack(fill="x")

    def _fallo(self, error) -> None:
        if error.estado == 403:
            self.app.es_admin = False
            self.app.reemplazar(PantallaClaveAdmin)
            return
        self._vaciar("")
        c.vacio(self.zona, "No pudimos cargar esta sección", error.mensaje, ("Reintentar", self.cargar)).pack(fill="x")

    def cargar(self) -> None:
        self._vaciar()
        metodo, pintar = {
            "resumen": ("admin_resumen", self._resumen),
            "denuncias": ("admin_denuncias", self._denuncias),
            "palabras": ("admin_reglas", self._palabras),
            "bloqueados": ("admin_bloqueados", self._bloqueados),
            "avisos": ("admin_avisos", self._avisos),
            "correos": ("admin_correos", self._correos),
        }[self.seccion_admin]
        self.app.pedir(metodo, al_terminar=pintar, al_fallar=self._fallo)

    def _accion(self, metodo: str, *args, mensaje: str = "Listo.") -> None:
        def listo(respuesta) -> None:
            self.app.avisar(mensaje)
            self.cargar()

        self.app.pedir(metodo, *args, al_terminar=listo, al_fallar=lambda err: self.app.avisar(err.mensaje, error=True))

    def salir(self) -> None:
        def listo(respuesta) -> None:
            self.app.es_admin = False
            self.app.avisar("Saliste de la administración.")
            self.app.ir_a_seccion("avisos")

        self.app.pedir("admin_salir", al_terminar=listo)

    # ------------------------------------------------------------------ secciones

    def _resumen(self, respuesta: dict) -> None:
        self._vaciar("")
        cifras = respuesta.get("cifras", {})
        grilla = tk.Frame(self.zona, bg=e.PAPEL)
        grilla.pack(fill="x")
        for i, (clave, texto) in enumerate(CIFRAS):
            caja = c.Caja(grilla)
            caja.grid(row=i // 3, column=i % 3, sticky="nsew", padx=(0 if i % 3 == 0 else 6, 0), pady=(0, 6))
            tk.Label(caja, text=str(cifras.get(clave, 0)), font=e.LETRAS.cifra, fg=e.TINTA, bg=e.SUAVE,
                     anchor="w").pack(fill="x")
            c.Parrafo(caja, texto, letra=e.LETRAS.chico, color=e.GRIS).pack(fill="x")
        for col in range(3):
            grilla.columnconfigure(col, weight=1, uniform="cifras")
        c.titulo(self.zona, "Sesiones de administración", 3).pack(fill="x", pady=(24, 0))
        c.suave(self.zona, "Si alguien más pudo haber visto la clave, cierra todas las sesiones de administración "
                           "(la tuya también) y cambia CLAVE_ADMIN en Render.", chico=True).pack(fill="x", pady=(2, 10))
        c.Boton(self.zona, "Cerrar todas las sesiones de administración", self._salir_todos,
                estilo="peligro").pack(anchor="w")

    def _salir_todos(self) -> None:
        if not self.app.confirmar("Cerrar sesiones", "Se cierran todas las sesiones de administración, también la "
                                                     "tuya.\n\n¿Seguir?"):
            return

        def listo(respuesta) -> None:
            self.app.es_admin = False
            self.app.avisar(f"Se cerraron {respuesta.get('cerradas', 0)} sesiones de administración.")
            self.app.ir_a_seccion("avisos")

        self.app.pedir("admin_salir_todos", al_terminar=listo)

    def _denuncias(self, respuesta: dict) -> None:
        self._vaciar("")
        grupos = respuesta.get("denuncias", [])
        if not grupos:
            c.vacio(self.zona, "No hay denuncias por revisar", "Cuando alguien denuncie un aviso, aparece aquí. Con 3 "
                                                               "denuncias, el aviso sale solo de la lista.").pack(fill="x")
            return
        momento = f.ahora()
        for grupo in grupos:
            aviso = grupo["aviso"]
            c.lista_de_avisos(self.zona, [aviso], momento, self._ver)
            caja = c.Caja(self.zona, color=e.ROJO_SUAVE)
            caja.pack(fill="x", pady=(0, 6))
            for d in grupo["denuncias"]:
                cuando = f.texto_hace(f.leer_fecha(d["momento"]), momento) if d.get("momento") else ""
                texto = f"{d['nombre_motivo']} ({cuando})" + (f": «{d['comentario']}»" if d.get("comentario") else "")
                c.Parrafo(caja, texto, letra=e.LETRAS.chico).pack(fill="x", pady=1)
            botones = tk.Frame(self.zona, bg=e.PAPEL)
            botones.pack(fill="x", pady=(0, 22))
            c.Boton(botones, "Está bien, descartar denuncias",
                    lambda i=aviso["id"]: self._accion("admin_descartar_denuncias", i, mensaje="Denuncias descartadas."),
                    estilo="secundario").pack(side="left")
            if not aviso.get("cancelado"):
                c.Boton(botones, "Sacar de la lista", lambda i=aviso["id"]: self._sacar(i), estilo="peligro").pack(
                    side="left", padx=(10, 0))

    def _ver(self, aviso: dict) -> None:
        from .aviso import PantallaAviso

        self.app.ir(PantallaAviso, aviso_id=aviso["id"])

    def _sacar(self, aviso_id: int) -> None:
        if self.app.confirmar("Sacar de la lista", "El aviso sale de la lista. A quienes se sumaron les aparecerá como "
                                                   "cancelado por la administración.\n\n¿Sacarlo?"):
            self._accion("admin_eliminar_aviso", aviso_id, mensaje="El aviso salió de la lista.")

    def _palabras(self, respuesta: dict) -> None:
        self._vaciar("")
        base = respuesta.get("base") or {}
        c.Parrafo(self.zona, f"El filtro trae de fábrica {base.get('palabras', '?')} palabras, "
                             f"{base.get('frases', '?')} frases y {base.get('reglas', '?')} reglas de contexto (para "
                             "cambiarlas hay que editar filtro_listas.py en el servidor). Aquí puedes sumar reglas "
                             "propias sin tocar el código.", color=e.GRIS).pack(fill="x")
        largo = respuesta.get("largo_max_regla", 60)

        c.titulo(self.zona, "Agregar una regla", 3).pack(fill="x", pady=(20, 8))
        formulario = tk.Frame(self.zona, bg=e.PAPEL)
        formulario.pack(fill="x")
        campos = {}
        for i, (clave, rotulo, ayuda) in enumerate((
                ("palabra", "Palabra o frase", "Ej: pico"),
                ("cerca_de", "Solo si aparece cerca de (opcional)", "Ej: chupa, mi, tu"),
                ("excepto", "Menos en (opcional)", "Ej: hora pico, y pico"))):
            col = tk.Frame(formulario, bg=e.PAPEL)
            col.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0))
            tk.Label(col, text=rotulo, font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL, anchor="w").pack(
                fill="x", pady=(0, 5))
            campos[clave] = c.Campo(col, ayuda, largo_max=largo * (4 if i else 1))
            campos[clave].pack(fill="x")
            formulario.columnconfigure(i, weight=1, uniform="regla")
        c.suave(self.zona, "Separa con comas. Sin «cerca de», la palabra se bloquea siempre.", chico=True).pack(
            fill="x", pady=(6, 0))

        def agregar() -> None:
            if not campos["palabra"].valor.strip():
                self.app.avisar("Escribe la palabra o frase.", error=True)
                return
            self._accion("admin_agregar_regla", campos["palabra"].valor, campos["cerca_de"].valor,
                         campos["excepto"].valor, mensaje="Regla agregada.")

        c.Boton(self.zona, "Agregar regla", agregar).pack(anchor="w", pady=(10, 0))

        c.titulo(self.zona, "Probar el filtro", 3).pack(fill="x", pady=(24, 8))
        fila = tk.Frame(self.zona, bg=e.PAPEL)
        fila.pack(fill="x")
        resultado = c.Parrafo(self.zona, "", letra=e.LETRAS.chico)

        def probar() -> None:
            texto = prueba.valor.strip()
            if not texto:
                return

            def listo(palabras) -> None:
                if palabras:
                    resultado.configure(text="Se bloquearía por: " + ", ".join(f"«{p}»" for p in palabras), fg=e.ROJO)
                else:
                    resultado.configure(text="Pasa: no tiene nada inapropiado.", fg=e.VERDE)

            self.app.pedir("admin_probar_filtro", texto, al_terminar=listo)

        c.Boton(fila, "Probar", probar, estilo="secundario", alto=40).pack(side="right", padx=(10, 0))
        prueba = c.Campo(fila, "Escribe un texto como lo escribiría alguien", al_enter=probar)
        prueba.pack(side="left", fill="x", expand=True)
        resultado.pack(fill="x", pady=(6, 0))

        reglas = respuesta.get("reglas", [])
        c.titulo(self.zona, f"Reglas propias ({len(reglas)})", 3).pack(fill="x", pady=(24, 6))
        if not reglas:
            c.suave(self.zona, "Todavía no hay reglas propias.").pack(fill="x")
        c.separador(self.zona).pack(fill="x")
        for regla in reglas:
            fila = tk.Frame(self.zona, bg=e.PAPEL, pady=8)
            fila.pack(fill="x")
            texto = tk.Frame(fila, bg=e.PAPEL)
            texto.pack(side="left", fill="x", expand=True)
            tk.Label(texto, text=regla["palabra"], font=e.LETRAS.texto_negrita, fg=e.TINTA, bg=e.PAPEL,
                     anchor="w").pack(fill="x")
            detalle = "Siempre" if regla.get("siempre") else "Cerca de: " + ", ".join(regla.get("cerca_de", []))
            if regla.get("excepto"):
                detalle += ". Menos en: " + ", ".join(regla["excepto"])
            c.Parrafo(texto, detalle, letra=e.LETRAS.chico, color=e.GRIS).pack(fill="x")
            c.Enlace(fila, "Borrar", lambda i=regla["id"]: self._accion("admin_borrar_regla", i,
                                                                       mensaje="Regla borrada."),
                     chico=True, color=e.ROJO).pack(side="right")
            c.separador(self.zona).pack(fill="x")

    def _bloqueados(self, respuesta: dict) -> None:
        self._vaciar("")
        lista = respuesta.get("bloqueados", [])
        cabeza = tk.Frame(self.zona, bg=e.PAPEL)
        cabeza.pack(fill="x")
        c.suave(cabeza, f"Lo que el filtro no dejó publicar en los últimos {respuesta.get('dias', 30)} días.").pack(
            side="left", fill="x", expand=True)
        if lista:
            c.Boton(cabeza, "Borrar el registro", self._borrar_bloqueados, estilo="peligro", alto=32).pack(side="right")
        if not lista:
            c.vacio(self.zona, "Nada bloqueado", "Cuando el filtro frene un título, un lugar o un comentario, "
                                                 "aparece aquí.").pack(fill="x")
            return
        momento = f.ahora()
        c.separador(self.zona).pack(fill="x", pady=(12, 0))
        for b in lista:
            fila = tk.Frame(self.zona, bg=e.PAPEL, pady=8)
            fila.pack(fill="x")
            cabeza = tk.Frame(fila, bg=e.PAPEL)
            cabeza.pack(fill="x")
            tk.Label(cabeza, text=b["campo"], font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL).pack(side="left")
            tk.Label(cabeza, text=f.texto_hace(f.leer_fecha(b["momento"]), momento), font=e.LETRAS.chico, fg=e.GRIS,
                     bg=e.PAPEL).pack(side="left", padx=(8, 0))
            for palabra in b.get("palabras", []):
                c.etiqueta(cabeza, palabra, e.ROJO, e.ROJO_SUAVE).pack(side="right", padx=(4, 0))
            c.Parrafo(fila, b["texto"]).pack(fill="x", pady=(2, 0))
            c.separador(self.zona).pack(fill="x")

    def _borrar_bloqueados(self) -> None:
        if self.app.confirmar("Borrar registro", "¿Borrar todo el registro de textos bloqueados?"):
            self._accion("admin_borrar_bloqueados", mensaje="Registro borrado.")

    def _avisos(self, respuesta: dict) -> None:
        self._vaciar("")
        avisos = respuesta.get("avisos", [])
        momento = f.leer_fecha(respuesta.get("ahora")) or f.ahora()
        cabeza = tk.Frame(self.zona, bg=e.PAPEL)
        cabeza.pack(fill="x")
        filtros = tk.Frame(cabeza, bg=e.PAPEL)
        filtros.pack(side="left")
        cuenta = {k: 0 for k, _ in FILTROS_AVISOS}
        for a in avisos:
            cuenta[estado_admin(a)] += 1
        cuenta["todos"] = len(avisos)
        for clave, texto in FILTROS_AVISOS:
            c.Opcion(filtros, f"{texto} ({cuenta[clave]})", clave == self.filtro_avisos,
                     lambda k=clave: self._filtrar(k)).pack(side="left", padx=(0, 6))
        if avisos:
            c.Boton(cabeza, "Borrar todos", self._borrar_todos, estilo="peligro", alto=32).pack(side="right")
        visibles = [a for a in avisos if self.filtro_avisos == "todos" or estado_admin(a) == self.filtro_avisos]
        tk.Frame(self.zona, height=14, bg=e.PAPEL).pack()
        if not visibles:
            c.vacio(self.zona, "No hay avisos aquí", "Prueba con otro filtro.").pack(fill="x")
            return
        for aviso in visibles:
            c.lista_de_avisos(self.zona, [aviso], momento, self._ver)
            botones = tk.Frame(self.zona, bg=e.PAPEL)
            botones.pack(fill="x", pady=(0, 16))
            if not aviso.get("cancelado") and aviso.get("abierto"):
                c.Enlace(botones, "Sacar de la lista", lambda i=aviso["id"]: self._sacar(i), chico=True,
                         color=e.ROJO).pack(side="left")
            c.Enlace(botones, "Borrar para siempre", lambda a=aviso: self._borrar(a), chico=True,
                     color=e.ROJO).pack(side="left", padx=(16, 0) if aviso.get("abierto") else (0, 0))

    def _filtrar(self, filtro: str) -> None:
        self.filtro_avisos = filtro
        self.cargar()

    def _borrar(self, aviso: dict) -> None:
        if self.app.confirmar("Borrar para siempre", f"Se borra «{aviso['titulo']}» con sus inscritos, comentarios y "
                                                     "denuncias. No se puede deshacer.\n\n¿Borrarlo?"):
            self._accion("admin_borrar_aviso", aviso["id"], mensaje="Aviso borrado para siempre.")

    def _borrar_todos(self) -> None:
        texto = simpledialog.askstring("Borrar todos los avisos",
                                       "Se borran TODOS los avisos con sus inscritos, comentarios y denuncias.\n"
                                       "No se puede deshacer. Para confirmar, escribe BORRAR:", parent=self.app.raiz)
        if texto is None:
            return
        self._accion("admin_borrar_todos", texto, mensaje="Se borraron todos los avisos.")

    def _correos(self, respuesta: dict) -> None:
        self._vaciar("")
        correos = respuesta.get("correos", [])
        c.Parrafo(self.zona, "Cada correo queda unido a un solo computador (o celular). Si alguien cambió de "
                             "computador, reinstaló o borró sus datos, libera su correo para que pueda entrar de "
                             "nuevo con un código.", color=e.GRIS).pack(fill="x")
        if not correos:
            c.vacio(self.zona, "No hay correos en uso", "Todavía no entra nadie.").pack(fill="x")
            return
        momento = f.ahora()
        c.separador(self.zona).pack(fill="x", pady=(14, 0))
        for correo in correos:
            fila = tk.Frame(self.zona, bg=e.PAPEL, pady=8)
            fila.pack(fill="x")
            texto = tk.Frame(fila, bg=e.PAPEL)
            texto.pack(side="left", fill="x", expand=True)
            tk.Label(texto, text=correo["nombre"], font=e.LETRAS.texto_negrita, fg=e.TINTA, bg=e.PAPEL,
                     anchor="w").pack(fill="x")
            usado = f.texto_hace(f.leer_fecha(correo["usado"]), momento) if correo.get("usado") else ""
            tk.Label(texto, text=f"{correo['correo']}   Último uso: {usado}", font=e.LETRAS.chico, fg=e.GRIS,
                     bg=e.PAPEL, anchor="w").pack(fill="x")
            c.Boton(fila, "Liberar", lambda co=correo["correo"]: self._liberar(co), estilo="secundario",
                    alto=32).pack(side="right")
            c.separador(self.zona).pack(fill="x")

    def _liberar(self, correo: str) -> None:
        if self.app.confirmar("Liberar correo", f"Se cierra la sesión de {correo} y podrá entrar de nuevo desde "
                                                "otro computador con un código.\n\n¿Liberarlo?"):
            self._accion("admin_liberar_correo", correo, mensaje="Correo liberado.")
