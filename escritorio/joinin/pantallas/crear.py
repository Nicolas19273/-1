"""
Publicar un aviso: un formulario como el de una página, con la vista previa
de cómo se verá en la lista. El servidor vuelve a revisar todo (largos,
fechas, palabras inapropiadas) y, si algo no está bien, dice qué cambiar.
"""

from __future__ import annotations

import tkinter as tk
from datetime import date, datetime, time, timedelta, timezone
from tkinter import ttk

from .. import componentes as c
from .. import estilo as e
from .. import formato as f
from ..app import Pantalla

DIAS_A_ELEGIR = 60
HORAS = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 15, 30, 45)]


def nombre_dia(dia: date, hoy: date) -> str:
    texto = f"{f.DIAS[dia.weekday()]} {dia.day} {f.MESES[dia.month - 1]}"
    if dia == hoy:
        return f"Hoy, {texto}"
    if dia == hoy + timedelta(days=1):
        return f"Mañana, {texto}"
    return texto.capitalize()


def zona_de(momento: datetime):
    return f.ZONA_HORARIA if f.ZONA_HORARIA is not None else (momento.tzinfo or timezone(timedelta(hours=-3)))


class PantallaCrear(Pantalla):
    seccion = "crear"

    def construir(self) -> None:
        cfg = self.app.config
        self.max_personas = cfg.get("max_personas", 40)
        self.categoria = "futbol"
        self.duracion = (cfg.get("duraciones") or [24, 48])[0]
        self.con_costo = False
        self.lat = self.lng = None
        self.lugar_marcado = ""
        self.ocupado = False
        self._previa_pendiente = None
        self.momento = f.ahora()
        self.hoy = self.momento.date()
        self.dias = [self.hoy + timedelta(days=i) for i in range(DIAS_A_ELEGIR)]

        cuerpo = self.cuerpo
        c.Enlace(cuerpo, "← Volver", self.app.volver, chico=True).pack(anchor="w")
        c.titulo(cuerpo, "Publicar un aviso", 1).pack(fill="x", pady=(10, 0))
        c.suave(cuerpo, "Cuéntale al resto qué van a hacer y cuántos les faltan. Lo verán todos los estudiantes "
                        "de la ULagos que usan Join In.").pack(fill="x", pady=(4, 0))
        self.formulario = tk.Frame(cuerpo, bg=e.PAPEL)
        self.formulario.pack(fill="x")
        self._armar_formulario(self.formulario)

    # ------------------------------------------------------------------ formulario

    def _seccion(self, padre, titulo: str, ayuda: str = "") -> tk.Frame:
        c.separador(padre).pack(fill="x", pady=(26, 0))
        c.titulo(padre, titulo, 2).pack(fill="x", pady=(18, 0))
        if ayuda:
            c.suave(padre, ayuda, chico=True).pack(fill="x", pady=(2, 0))
        marco = tk.Frame(padre, bg=e.PAPEL)
        marco.pack(fill="x", pady=(12, 0))
        return marco

    def _rotulo(self, padre, texto: str, arriba: int = 0) -> None:
        tk.Label(padre, text=texto, font=e.LETRAS.chico_negrita, fg=e.TINTA, bg=e.PAPEL,
                 anchor="w").pack(fill="x", pady=(arriba, 5))

    def _armar_formulario(self, padre) -> None:
        cfg = self.app.config
        largo_titulo = (cfg.get("largo_titulo") or [3, 80])[1]
        largo_lugar = (cfg.get("largo_lugar") or [3, 120])[1]

        # ¿Qué van a hacer?
        q = self._seccion(padre, "¿Qué van a hacer?")
        self._rotulo(q, "Categoría")
        self.categorias = c.Flujo(q, espacio_x=6, espacio_y=6)
        self.categorias.pack(fill="x")
        self._pintar_categorias()
        self._rotulo(q, "Título", arriba=16)
        self.campo_titulo = c.Campo(q, "Ej: Pichanga 7 vs 7, nos falta uno", largo_max=largo_titulo,
                                    al_cambiar=self.cambio)
        self.campo_titulo.pack(fill="x")
        self.campo_titulo.entrada.bind("<FocusOut>", lambda ev: self.revisar(self.campo_titulo.valor, self.error_titulo,
                                                                              "El título"), add="+")
        self.error_titulo = self._error(q)
        self._rotulo(q, "Detalles (opcional)", arriba=14)
        self.campo_detalles = c.AreaTexto(q, lineas=3, largo_max=cfg.get("largo_max_descripcion", 500))
        self.campo_detalles.pack(fill="x")
        self.campo_detalles.texto.bind("<FocusOut>", lambda ev: self.revisar(self.campo_detalles.valor,
                                                                             self.error_detalles, "Los detalles"),
                                       add="+")
        c.suave(q, "Lo que conviene saber antes de ir: qué llevar, si se paga algo, el nivel.", chico=True).pack(
            fill="x", pady=(4, 0))
        self.error_detalles = self._error(q)

        # ¿Cuándo?
        q = self._seccion(padre, "¿Cuándo?")
        fila = tk.Frame(q, bg=e.PAPEL)
        fila.pack(fill="x")
        col_dia = tk.Frame(fila, bg=e.PAPEL)
        col_dia.pack(side="left")
        self._rotulo(col_dia, "Día")
        self.selector_dia = ttk.Combobox(col_dia, values=[nombre_dia(d, self.hoy) for d in self.dias], state="readonly",
                                         width=22, font=e.LETRAS.texto)
        self.selector_dia.current(0)
        self.selector_dia.pack(anchor="w")
        col_hora = tk.Frame(fila, bg=e.PAPEL)
        col_hora.pack(side="left", padx=(18, 0))
        self._rotulo(col_hora, "Hora")
        self.selector_hora = ttk.Combobox(col_hora, values=HORAS, state="readonly", width=8, font=e.LETRAS.texto)
        siguiente = (self.momento + timedelta(hours=2)).replace(minute=0)
        self.selector_hora.set(f"{siguiente.hour:02d}:00")
        if siguiente.date() != self.hoy:
            self.selector_dia.current(1)
        self.selector_hora.pack(anchor="w")
        for selector in (self.selector_dia, self.selector_hora):
            selector.bind("<<ComboboxSelected>>", lambda ev: self.cambio())
        self._rotulo(q, "El aviso dura", arriba=16)
        self.duraciones = tk.Frame(q, bg=e.PAPEL)
        self.duraciones.pack(fill="x")
        self._pintar_duracion()
        c.suave(q, "Sale de la lista antes si se completa el grupo o si llega la hora del evento.", chico=True).pack(
            fill="x", pady=(6, 0))

        # ¿Dónde?
        q = self._seccion(padre, "¿Dónde?", "Escribe el lugar como lo diría cualquiera. Si lo buscas en el mapa, "
                                             "el aviso tendrá «Cómo llegar».")
        self._rotulo(q, "Lugar")
        fila = tk.Frame(q, bg=e.PAPEL)
        fila.pack(fill="x")
        c.Boton(fila, "Buscar en el mapa", self.buscar_lugar, estilo="secundario", alto=40).pack(side="right",
                                                                                               padx=(10, 0))
        self.campo_lugar = c.Campo(fila, "Ej: Cancha sintética Campus Chuyaca", largo_max=largo_lugar,
                                   al_cambiar=self.cambio, al_enter=self.buscar_lugar)
        self.campo_lugar.pack(side="left", fill="x", expand=True)
        self.campo_lugar.entrada.bind("<FocusOut>", lambda ev: self.revisar(self.campo_lugar.valor, self.error_lugar,
                                                                             "El lugar"), add="+")
        self.error_lugar = self._error(q)
        self.resultados = tk.Frame(q, bg=e.PAPEL)
        self.resultados.pack(fill="x")

        # ¿Cuántos son?
        q = self._seccion(padre, "¿Cuántos son?", f"Cuenta a todos, contigo incluido (máximo {self.max_personas}).")
        fila = tk.Frame(q, bg=e.PAPEL)
        fila.pack(fill="x")
        col = tk.Frame(fila, bg=e.PAPEL)
        col.pack(side="left")
        self._rotulo(col, "Ya somos")
        self.actuales = c.Contador(col, 1, 1, self.max_personas - 1, self.cambio_personas)
        self.actuales.pack(anchor="w")
        col = tk.Frame(fila, bg=e.PAPEL)
        col.pack(side="left", padx=(36, 0))
        self._rotulo(col, "Necesitamos en total")
        self.necesarias = c.Contador(col, 4, 2, self.max_personas, self.cambio_personas)
        self.necesarias.pack(anchor="w")
        self.faltan = tk.Frame(q, bg=e.PAPEL)
        self.faltan.pack(fill="x", pady=(12, 0))
        self.cambio_personas(previa=False)

        # ¿Tiene costo?
        q = self._seccion(padre, "¿Tiene costo?", "Si hay que pagar algo (la cancha, la entrada, el bus), cuánto "
                                                  "le toca a cada uno.")
        self.costos = tk.Frame(q, bg=e.PAPEL)
        self.costos.pack(fill="x")
        self.fila_valor = tk.Frame(q, bg=e.PAPEL)
        tk.Label(self.fila_valor, text="$", font=e.LETRAS.h3, fg=e.TINTA, bg=e.PAPEL).pack(side="left", padx=(0, 6))
        self.campo_valor = c.Campo(self.fila_valor, "2.000", largo_max=9, al_cambiar=self.cambio, ancho=10)
        self.campo_valor.pack(side="left")
        tk.Label(self.fila_valor, text="por persona", font=e.LETRAS.texto, fg=e.GRIS, bg=e.PAPEL).pack(side="left",
                                                                                                    padx=(8, 0))
        self._pintar_costo()

        # Vista previa y publicar
        c.separador(padre).pack(fill="x", pady=(26, 0))
        c.titulo(padre, "Así se verá en la lista", 2).pack(fill="x", pady=(18, 8))
        self.previa = tk.Frame(padre, bg=e.PAPEL)
        self.previa.pack(fill="x")
        self.error_general = c.Caja(padre, color=e.ROJO_SUAVE)
        self.texto_error = c.Parrafo(self.error_general, "", color=e.ROJO)
        self.texto_error.pack(fill="x")
        self.botones = tk.Frame(padre, bg=e.PAPEL)
        self.botones.pack(fill="x", pady=(22, 10))
        self.boton_publicar = c.Boton(self.botones, "Publicar aviso", self.publicar, alto=42,
                                      letra=e.LETRAS.texto_negrita, ancho=170)
        self.boton_publicar.pack(side="left")
        c.Enlace(self.botones, "Cancelar", self.app.volver, color=e.GRIS).pack(side="left", padx=(16, 0))
        self._pintar_previa()

    def _error(self, padre) -> c.Parrafo:
        error = c.Parrafo(padre, "", letra=e.LETRAS.chico, color=e.ROJO)
        error.pack(fill="x", pady=(4, 0))
        return error

    # ------------------------------------------------------------------ partes que cambian

    def _pintar_categorias(self) -> None:
        self.categorias.vaciar()
        for cat in self.app.config.get("categorias", []):
            self.categorias.agregar(c.Opcion(self.categorias, cat["nombre"], cat["clave"] == self.categoria,
                                             lambda k=cat["clave"]: self.elegir_categoria(k)))

    def elegir_categoria(self, clave: str) -> None:
        self.categoria = clave
        self._pintar_categorias()
        self.cambio()

    def _pintar_duracion(self) -> None:
        for hijo in self.duraciones.winfo_children():
            hijo.destroy()
        for horas in self.app.config.get("duraciones") or [24, 48]:
            c.Opcion(self.duraciones, f"{horas} horas", horas == self.duracion,
                     lambda h=horas: self.elegir_duracion(h)).pack(side="left", padx=(0, 6))

    def elegir_duracion(self, horas: int) -> None:
        self.duracion = horas
        self._pintar_duracion()

    def cambio_personas(self, previa: bool = True) -> None:
        if self.necesarias.valor <= self.actuales.valor:
            self.necesarias.poner(self.actuales.valor + 1)
        for hijo in self.faltan.winfo_children():
            hijo.destroy()
        faltan = self.necesarias.valor - self.actuales.valor
        c.marcado(self.faltan, f.texto_faltan(faltan)).pack(side="left")
        c.Cupos(self.faltan, self.actuales.valor, self.necesarias.valor).pack(side="left", padx=(12, 0), pady=(4, 0))
        if previa:
            self.cambio()

    def _pintar_costo(self) -> None:
        for hijo in self.costos.winfo_children():
            hijo.destroy()
        c.Opcion(self.costos, "Gratis", not self.con_costo, lambda: self.elegir_costo(False)).pack(side="left")
        c.Opcion(self.costos, "Con costo", self.con_costo, lambda: self.elegir_costo(True)).pack(side="left",
                                                                                                 padx=(6, 0))
        if self.con_costo:
            self.fila_valor.pack(fill="x", pady=(12, 0))
        else:
            self.fila_valor.pack_forget()

    def elegir_costo(self, con_costo: bool) -> None:
        self.con_costo = con_costo
        self._pintar_costo()
        self.cambio()
        if con_costo:
            self.campo_valor.enfocar()

    def cambio(self) -> None:
        """Algo cambió en el formulario: la vista previa se redibuja (un poco después, para no parpadear)."""
        if self._previa_pendiente is not None:
            self.after_cancel(self._previa_pendiente)
        self._previa_pendiente = self.after(150, self._pintar_previa)

    def _valor(self) -> int:
        limpio = self.campo_valor.valor.replace("$", "").replace(".", "").replace(" ", "")
        return int(limpio) if self.con_costo and limpio.isdigit() else 0

    def _pintar_previa(self) -> None:
        self._previa_pendiente = None
        for hijo in self.previa.winfo_children():
            hijo.destroy()
        nombre = next((x["nombre"] for x in self.app.config.get("categorias", []) if x["clave"] == self.categoria),
                      "Otro")
        aviso = {
            "titulo": self.campo_titulo.valor.strip() or "Tu título",
            "categoria": self.categoria,
            "nombre_categoria": nombre,
            "inicio_evento": self.inicio_evento(),
            "lugar": self.campo_lugar.valor.strip() or "El lugar",
            "valor": self._valor(),
            "ocupados": self.actuales.valor,
            "personas_necesarias": self.necesarias.valor,
            "cupos_libres": self.necesarias.valor - self.actuales.valor,
            "creador": self.app.nombre,
            "es_mio": True,
        }
        c.lista_de_avisos(self.previa, [aviso], f.ahora(), None)

    # ------------------------------------------------------------------ revisar mientras se escribe

    def revisar(self, texto: str, error: c.Parrafo, campo: str) -> None:
        texto = texto.strip()
        if not texto:
            error.configure(text="")
            return

        def listo(respuesta: dict) -> None:
            palabras = respuesta.get("palabras", []) if isinstance(respuesta, dict) else respuesta
            if palabras:
                lista = ", ".join(f"«{p}»" for p in palabras)
                verbo = "tienen" if campo == "Los detalles" else "tiene"
                error.configure(text=f"{campo} {verbo} palabras inapropiadas ({lista}). Cámbialas para poder publicar.")
            else:
                error.configure(text="")

        self.app.pedir("revisar_texto", texto, al_terminar=lambda palabras: listo({"palabras": palabras}),
                       al_fallar=lambda err: None)

    # ------------------------------------------------------------------ lugares

    def buscar_lugar(self) -> None:
        consulta = self.campo_lugar.valor.strip()
        for hijo in self.resultados.winfo_children():
            hijo.destroy()
        if not consulta:
            self.error_lugar.configure(text="Escribe qué lugar buscar (por ejemplo, «cancha Chuyaca»).")
            return
        self.error_lugar.configure(text="")
        c.suave(self.resultados, "Buscando…", chico=True).pack(fill="x", pady=(8, 0))

        def listo(lugares: list[dict]) -> None:
            for hijo in self.resultados.winfo_children():
                hijo.destroy()
            caja = c.Caja(self.resultados)
            caja.pack(fill="x", pady=(10, 0))
            if not lugares:
                c.Parrafo(caja, f"No encontramos «{consulta}» en {self.app.config.get('zona', {}).get('nombre', 'Osorno')}"
                                ". Prueba con otras palabras o deja el lugar escrito tal cual.").pack(fill="x")
            for lugar in lugares:
                fila = tk.Frame(caja, bg=e.SUAVE)
                fila.pack(fill="x", pady=3)
                c.Enlace(fila, lugar["nombre"], lambda l=lugar: self.elegir_lugar(l)).pack(side="left")
                if lugar.get("detalle"):
                    tk.Label(fila, text=lugar["detalle"], font=e.LETRAS.chico, fg=e.GRIS, bg=e.SUAVE).pack(
                        side="left", padx=(10, 0))
            pie = tk.Frame(caja, bg=e.SUAVE)
            pie.pack(fill="x", pady=(8, 0))
            tk.Label(pie, text="Datos de mapas © OpenStreetMap", font=e.LETRAS.chico, fg=e.GRIS, bg=e.SUAVE).pack(
                side="left")
            c.Enlace(pie, "Cerrar", self._cerrar_resultados, chico=True, color=e.GRIS).pack(side="right")

        def fallo(error) -> None:
            for hijo in self.resultados.winfo_children():
                hijo.destroy()
            self.error_lugar.configure(text=error.mensaje)

        self.app.pedir("buscar_lugares", consulta, al_terminar=listo, al_fallar=fallo)

    def _cerrar_resultados(self) -> None:
        for hijo in self.resultados.winfo_children():
            hijo.destroy()
        self._pintar_ubicacion()

    def elegir_lugar(self, lugar: dict) -> None:
        self.campo_lugar.poner(lugar.get("texto") or lugar["nombre"])
        self.lat, self.lng = lugar.get("lat"), lugar.get("lng")
        self.lugar_marcado = lugar["nombre"]
        self._cerrar_resultados()
        self.cambio()

    def _pintar_ubicacion(self) -> None:
        for hijo in self.resultados.winfo_children():
            hijo.destroy()
        if self.lat is None:
            return
        fila = tk.Frame(self.resultados, bg=e.PAPEL)
        fila.pack(fill="x", pady=(8, 0))
        c.etiqueta(fila, "Ubicación marcada en el mapa").pack(side="left")
        c.Enlace(fila, "Quitar", self.quitar_ubicacion, chico=True, color=e.GRIS).pack(side="left", padx=(10, 0))

    def quitar_ubicacion(self) -> None:
        self.lat = self.lng = None
        self.lugar_marcado = ""
        self._pintar_ubicacion()

    # ------------------------------------------------------------------ publicar

    def inicio_evento(self) -> str:
        indice = max(self.selector_dia.current(), 0)
        hora, minuto = (int(x) for x in (self.selector_hora.get() or "20:00").split(":"))
        momento = datetime.combine(self.dias[indice], time(hora, minuto))
        return momento.replace(tzinfo=zona_de(self.momento)).isoformat()

    def campos(self) -> dict:
        return {
            "titulo": self.campo_titulo.valor.strip(),
            "categoria": self.categoria,
            "descripcion": self.campo_detalles.valor.strip(),
            "lugar": self.campo_lugar.valor.strip(),
            "lat": self.lat,
            "lng": self.lng,
            "inicio_evento": self.inicio_evento(),
            "personas_actuales": self.actuales.valor,
            "personas_necesarias": self.necesarias.valor,
            "duracion_horas": self.duracion,
            "valor": self.campo_valor.valor.strip() if self.con_costo else 0,
        }

    def _mostrar_error(self, mensaje: str) -> None:
        self.texto_error.configure(text=mensaje)
        self.error_general.pack(fill="x", pady=(18, 0), before=self.botones)

    def publicar(self) -> None:
        if self.ocupado:
            return
        if self.con_costo and not self.campo_valor.valor.strip():
            self._mostrar_error("Escribe cuánto paga cada persona, o elige «Gratis».")
            return
        self.ocupado = True
        self.error_general.pack_forget()
        self.boton_publicar.configurar(texto="Publicando…", activo=False)

        def fallo(error) -> None:
            self.ocupado = False
            self.boton_publicar.configurar(texto="Publicar aviso", activo=True)
            self._mostrar_error(error.mensaje)

        self.app.pedir("crear_aviso", self.campos(), al_terminar=self._publicado, al_fallar=fallo)

    def _publicado(self, respuesta: dict) -> None:
        self.ocupado = False
        aviso = respuesta["aviso"]
        self.formulario.destroy()
        self.pagina.arriba()
        listo = tk.Frame(self.cuerpo, bg=e.PAPEL)
        listo.pack(fill="x", pady=(20, 0))
        caja = c.Caja(listo, color=e.VERDE_SUAVE)
        caja.pack(fill="x")
        tk.Label(caja, text="¡Listo, tu aviso está publicado!", font=e.LETRAS.h2, fg=e.VERDE, bg=e.VERDE_SUAVE,
                 anchor="w").pack(fill="x")
        c.Parrafo(caja, "Ya aparece en la lista para todos. En «Mi buzón» ves cómo se va llenando. Si quieres "
                        "que se llene más rápido, copia la invitación y mándala a tus grupos.").pack(
            fill="x", pady=(4, 0))
        c.lista_de_avisos(listo, [aviso], f.ahora(), None)
        botones = tk.Frame(listo, bg=e.PAPEL)
        botones.pack(fill="x", pady=(18, 0))
        c.Boton(botones, "Ver el aviso", lambda: self._ver(aviso["id"])).pack(side="left")
        c.Boton(botones, "Copiar invitación", lambda: self.app.copiar(
            f.texto_para_compartir(aviso, f.ahora(), self.app.enlace_descarga()),
            "Copiamos la invitación. Pégala en WhatsApp o donde quieras."), estilo="secundario").pack(side="left",
                                                                                                    padx=(10, 0))
        c.Enlace(botones, "Volver a los avisos", lambda: self.app.ir_a_seccion("avisos")).pack(side="left",
                                                                                               padx=(16, 0))
        self.app.avisar("Aviso publicado.")

    def _ver(self, aviso_id: int) -> None:
        from .aviso import PantallaAviso

        self.app.reemplazar(PantallaAviso, aviso_id=aviso_id)

    def llenar_ejemplo(self) -> None:
        """Para las capturas: un aviso a medio escribir."""
        self.elegir_categoria("estudio")
        self.campo_titulo.poner("Repaso de Física I antes del control")
        self.campo_detalles.poner("Traigan las guías 3 y 4. Hay café.")
        self.campo_lugar.poner("Biblioteca Campus Chuyaca, sala 2")
        self.actuales.poner(2)
        self.necesarias.poner(5)
        self.cambio_personas()
        self.elegir_costo(True)
        self.campo_valor.poner("1.000")
        self._pintar_previa()
