"""
AppJoinIn: la ventana del programa, la barra de arriba, el cambio entre
pantallas y los pedidos al servidor.

Cada pantalla (carpeta pantallas/) es una clase que se arma dentro de la
ventana. La app guarda un historial para el «Volver». Los pedidos al servidor
corren en segundo plano (tareas.py) y, si fallan, se muestra el mensaje que
manda el servidor.
"""

from __future__ import annotations

import os
import time
import tkinter as tk
import webbrowser
from tkinter import messagebox
from typing import Any, Callable

from . import actualizar, cliente
from . import componentes as c
from . import estilo as e
from .cliente import ClienteAPI, ErrorServidor
from .sesion import Sesion
from .tareas import Tareas
from .version import VERSION


class ToquesSecretos:
    """Cinco clics seguidos (en menos de 3 segundos) sobre el logo abren la administración."""

    VECES = 5
    SEGUNDOS = 3.0

    def __init__(self, al_completar: Callable[[], None], reloj: Callable[[], float] = time.monotonic):
        self.al_completar = al_completar
        self.reloj = reloj
        self.toques: list[float] = []

    def tocar(self, evento=None) -> None:
        ahora = self.reloj()
        self.toques = [t for t in self.toques if ahora - t <= self.SEGUNDOS] + [ahora]
        if len(self.toques) >= self.VECES:
            self.toques = []
            self.al_completar()


class Pantalla(tk.Frame):
    """Una pantalla del programa. Las subclases arman su contenido en construir() y lo llenan en cargar()."""

    con_encabezado = True
    seccion = ""  # qué enlace de la barra de arriba queda marcado
    ancho_columna = e.ANCHO_COLUMNA

    def __init__(self, app: "AppJoinIn", **datos: Any):
        super().__init__(app.zona, bg=e.PAPEL)
        self.app = app
        self.datos = datos
        self.pagina = c.Pagina(self, ancho_max=self.ancho_columna)
        self.pagina.pack(fill="both", expand=True)
        self.cuerpo = self.pagina.cuerpo
        self.construir()
        self.cargar()

    def construir(self) -> None:
        pass

    def cargar(self) -> None:
        pass

    def al_volver(self) -> None:
        """Cuando se vuelve a esta pantalla desde otra (por defecto, se recarga)."""
        self.cargar()


class Encabezado(tk.Frame):
    """La barra de arriba: logo, secciones, «Publicar un aviso» y la cuenta."""

    def __init__(self, app: "AppJoinIn"):
        super().__init__(app.raiz, bg=e.PAPEL)
        self.app = app
        fila = tk.Frame(self, bg=e.PAPEL, padx=24, pady=12)
        fila.pack(fill="x")

        self.secreto = ToquesSecretos(app.ir_a_admin)
        marca = tk.Frame(fila, bg=e.PAPEL, cursor="hand2")
        marca.pack(side="left")
        c.Ficha(marca, 32).pack(side="left")
        tk.Label(marca, text="Join In", font=e.LETRAS.marca, fg=e.TINTA, bg=e.PAPEL).pack(side="left", padx=(10, 0))
        for w in (marca, *marca.winfo_children()):
            w.bind("<Button-1>", self._logo)
        self.marca = marca

        self.secciones: dict[str, tuple[tk.Label, tk.Frame]] = {}
        nav = tk.Frame(fila, bg=e.PAPEL)
        nav.pack(side="left", padx=(36, 0))
        for clave, texto in (("avisos", "Avisos"), ("buzon", "Mi buzón")):
            caja = tk.Frame(nav, bg=e.PAPEL)
            caja.pack(side="left", padx=(0, 22))
            rotulo = tk.Label(caja, text=texto, font=e.LETRAS.texto, fg=e.TINTA, bg=e.PAPEL, cursor="hand2")
            rotulo.pack()
            raya = tk.Frame(caja, height=2, bg=e.PAPEL)
            raya.pack(fill="x", pady=(3, 0))
            rotulo.bind("<Button-1>", lambda ev, k=clave: self.app.ir_a_seccion(k))
            self.secciones[clave] = (rotulo, raya)

        self.cuenta = tk.Label(fila, text="", font=e.LETRAS.texto, fg=e.TINTA, bg=e.PAPEL, cursor="hand2", padx=6)
        self.cuenta.pack(side="right")
        self.cuenta.bind("<Button-1>", self._menu_cuenta)
        self.publicar = c.Boton(fila, "Publicar un aviso", lambda: self.app.ir_a_seccion("crear"), icono="+")
        self.publicar.pack(side="right", padx=(0, 18))
        c.separador(self).pack(fill="x")

    def _logo(self, evento=None) -> None:
        self.secreto.tocar()
        if self.app.actual is not None and type(self.app.actual).__name__ != "PantallaTablero":
            self.app.ir_a_seccion("avisos")

    def marcar(self, seccion: str) -> None:
        for clave, (rotulo, raya) in self.secciones.items():
            activa = clave == seccion
            rotulo.configure(font=e.LETRAS.texto_negrita if activa else e.LETRAS.texto)
            raya.configure(bg=e.VERDE if activa else e.PAPEL)

    def poner_nombre(self, nombre: str) -> None:
        primero = (nombre or "").split()[0] if nombre else "Cuenta"
        self.cuenta.configure(text=f"{primero}  ▾")

    def _menu_cuenta(self, evento=None) -> None:
        menu = self.app.menu_cuenta()
        x = self.cuenta.winfo_rootx()
        y = self.cuenta.winfo_rooty() + self.cuenta.winfo_height() + 4
        try:
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()


class AppJoinIn:
    def __init__(self, raiz: tk.Tk, url: str | None = None, sesion: Sesion | None = None,
                 abrir_web: Callable[[str], Any] = webbrowser.open,
                 buscar_version: Callable[[], dict | None] = cliente.ultima_version_publicada):
        self.raiz = raiz
        self.sesion = sesion or Sesion()
        self.api = ClienteAPI(self.sesion.token, url)
        self.abrir_web = abrir_web
        self.buscar_version = buscar_version
        self.tareas = Tareas(raiz)
        self.config: dict = {}
        self.nombre = ""
        self.es_admin = False
        self.version_nueva: dict | None = None
        self.historial: list[tuple[type, dict]] = []
        self.actual: Pantalla | None = None
        self._toast_id = None

        raiz.configure(bg=e.PAPEL)
        self.encabezado = Encabezado(self)
        self.barra_version = tk.Frame(raiz, bg=e.RESALTE)
        self.zona = tk.Frame(raiz, bg=e.PAPEL)
        self.zona.pack(fill="both", expand=True)
        self.toast = tk.Label(raiz, text="", bg=e.TINTA, fg=e.BLANCO, font=e.LETRAS.texto, padx=16, pady=9)

    # ------------------------------------------------------------------ pedidos al servidor

    def pedir(self, metodo: str, *args, al_terminar: Callable[[dict], None] | None = None,
              al_fallar: Callable[[ErrorServidor], None] | None = None, **kwargs) -> None:
        """
        Llama a ClienteAPI.<metodo> en segundo plano. Si el servidor dice que no
        hay sesión, vuelve al ingreso; otros errores van a al_fallar (o a un aviso abajo).
        """
        funcion = getattr(self.api, metodo)

        def fallo(error: Exception) -> None:
            if not isinstance(error, ErrorServidor):
                error = ErrorServidor("Algo falló. Intenta de nuevo.", 0)
            if error.estado == 401 and metodo not in ("verificar_codigo", "registrar", "pedir_codigo"):
                self.sin_sesion()
                return
            if al_fallar is not None:
                al_fallar(error)
            else:
                self.avisar(error.mensaje, error=True)

        self.tareas.lanzar(lambda: funcion(*args, **kwargs), al_terminar, fallo)

    # ------------------------------------------------------------------ pantallas

    def _poner(self, pantalla: Pantalla) -> None:
        if self.actual is not None:
            self.actual.destroy()
        self.actual = pantalla
        if pantalla.con_encabezado:
            if not self.encabezado.winfo_ismapped():
                self.encabezado.pack(fill="x", before=self.zona)
            self.encabezado.marcar(pantalla.seccion)
        else:
            self.encabezado.pack_forget()
        self._pintar_barra_version()
        pantalla.pack(fill="both", expand=True)

    def ir(self, clase: type, **datos) -> Pantalla:
        """Abre una pantalla nueva (la anterior queda en el historial para «Volver»)."""
        if self.actual is not None:
            self.historial.append((type(self.actual), self.actual.datos))
        pantalla = clase(self, **datos)
        self._poner(pantalla)
        return pantalla

    def reemplazar(self, clase: type, **datos) -> Pantalla:
        """Abre una pantalla sin dejar la actual en el historial."""
        pantalla = clase(self, **datos)
        self._poner(pantalla)
        return pantalla

    def empezar_en(self, clase: type, **datos) -> Pantalla:
        """Abre una pantalla y olvida el historial (por ejemplo, al ingresar)."""
        self.historial = []
        return self.reemplazar(clase, **datos)

    def volver(self) -> None:
        if not self.historial:
            from .pantallas.tablero import PantallaTablero

            self.empezar_en(PantallaTablero)
            return
        clase, datos = self.historial.pop()
        self.reemplazar(clase, **datos)

    def ir_a_seccion(self, seccion: str) -> None:
        from .pantallas.buzon import PantallaBuzon
        from .pantallas.crear import PantallaCrear
        from .pantallas.tablero import PantallaTablero

        if seccion == "avisos":
            self.empezar_en(PantallaTablero)
        elif seccion == "buzon":
            self.empezar_en(PantallaBuzon)
            self.historial = [(PantallaTablero, {})]
        elif seccion == "crear":
            if type(self.actual).__name__ == "PantallaCrear":
                return
            self.ir(PantallaCrear)

    def ir_a_admin(self) -> None:
        from .pantallas.admin import PantallaAdmin, PantallaClaveAdmin

        if self.es_admin:
            self.ir(PantallaAdmin)
        else:
            self.ir(PantallaClaveAdmin)

    # ------------------------------------------------------------------ inicio y sesión

    def iniciar(self) -> None:
        from .pantallas.inicio import PantallaConectando

        self.empezar_en(PantallaConectando)

    def ingreso_listo(self, nombre: str, es_admin: bool = False) -> None:
        from .pantallas.tablero import PantallaTablero

        self.nombre = nombre
        self.es_admin = es_admin
        self.encabezado.poner_nombre(nombre)
        self.empezar_en(PantallaTablero)
        self.revisar_version()

    def sin_sesion(self) -> None:
        from .pantallas.ingreso import PantallaIngreso

        self.nombre = ""
        self.es_admin = False
        self.empezar_en(PantallaIngreso)

    def cerrar_sesion(self) -> None:
        if not self.confirmar("Cerrar sesión",
                              "Vas a cerrar la sesión en este computador. Para volver a entrar, te pediremos "
                              "un código nuevo por correo.\n\n¿Cerrar sesión?"):
            return
        self.pedir("salir", al_terminar=lambda r: self.sin_sesion())

    def menu_cuenta(self) -> tk.Menu:
        menu = tk.Menu(self.raiz, tearoff=False, bg=e.PAPEL, fg=e.TINTA, activebackground=e.VERDE_SUAVE,
                       activeforeground=e.TINTA, font=e.LETRAS.texto, bd=1, relief="solid")
        if self.nombre:
            menu.add_command(label=self.nombre, state="disabled")
            menu.add_separator()
        menu.add_command(label="Mi buzón", command=lambda: self.ir_a_seccion("buzon"))
        if self.es_admin:
            menu.add_command(label="Administración", command=self.ir_a_admin)
        menu.add_command(label="Buscar actualizaciones", command=lambda: self.revisar_version(manual=True))
        menu.add_separator()
        menu.add_command(label="Cerrar sesión", command=self.cerrar_sesion)
        menu.add_separator()
        menu.add_command(label=f"Join In {VERSION}", state="disabled")
        return menu

    # ------------------------------------------------------------------ actualizaciones

    def revisar_version(self, manual: bool = False) -> None:
        def listo(nueva: dict | None) -> None:
            if nueva and cliente.es_mas_nueva(nueva["version"], VERSION) and VERSION != "dev":
                self.version_nueva = nueva
                self._pintar_barra_version()
            elif nueva and VERSION == "dev" and manual:
                self.avisar(f"Estás usando el código. La versión publicada es la {nueva['version']}.")
            elif manual:
                self.avisar("Tienes la versión más nueva de Join In.")

        def fallo(error: Exception) -> None:
            if manual:
                self.avisar("No pudimos revisar si hay una versión nueva. Intenta más tarde.", error=True)

        self.tareas.lanzar(self.buscar_version, listo, fallo)

    def _pintar_barra_version(self) -> None:
        for hijo in self.barra_version.winfo_children():
            hijo.destroy()
        nueva = self.version_nueva
        if not nueva or self.actual is None or not self.actual.con_encabezado:
            self.barra_version.pack_forget()
            return
        fila = tk.Frame(self.barra_version, bg=e.RESALTE, padx=24, pady=8)
        fila.pack(fill="x")
        tk.Label(fila, text=f"Hay una versión nueva de Join In ({nueva['version']}).", bg=e.RESALTE, fg=e.TINTA,
                 font=e.LETRAS.texto_negrita).pack(side="left")
        explicacion = ("Se instala encima de esta y no pierdes tu sesión." if actualizar.es_exe()
                       else "Bájala desde la página de versiones.")
        tk.Label(fila, text=explicacion, bg=e.RESALTE, fg=e.TINTA, font=e.LETRAS.texto).pack(side="left", padx=(8, 0))
        c.Enlace(fila, "Ahora no", self._ocultar_version, chico=True, color=e.TINTA).pack(side="right")
        c.Boton(fila, "Actualizar", self.actualizar_programa, estilo="secundario", alto=32).pack(side="right",
                                                                                                padx=(0, 14))
        if not self.barra_version.winfo_ismapped():
            self.barra_version.pack(fill="x", before=self.zona)

    def _ocultar_version(self) -> None:
        self.version_nueva = None
        self._pintar_barra_version()

    def actualizar_programa(self) -> None:
        nueva = self.version_nueva or {}
        if not actualizar.es_exe() or not nueva.get("exe"):
            self.abrir_web(nueva.get("pagina") or cliente.URL_PAGINA_VERSIONES)
            return
        ventana = tk.Toplevel(self.raiz, bg=e.PAPEL, padx=28, pady=22)
        ventana.title("Actualizando Join In")
        ventana.transient(self.raiz)
        ventana.resizable(False, False)
        tk.Label(ventana, text=f"Bajando Join In {nueva['version']}…", font=e.LETRAS.h3, bg=e.PAPEL,
                 fg=e.TINTA).pack(anchor="w")
        progreso = tk.Label(ventana, text="0 %", font=e.LETRAS.texto, bg=e.PAPEL, fg=e.GRIS)
        progreso.pack(anchor="w", pady=(6, 0))
        tk.Label(ventana, text="Al terminar, Join In se cierra y se abre solo con la versión nueva.",
                 font=e.LETRAS.chico, bg=e.PAPEL, fg=e.GRIS).pack(anchor="w", pady=(10, 0))
        avance = {"valor": 0.0}

        def mostrar_avance() -> None:
            if ventana.winfo_exists():
                progreso.configure(text=f"{round(avance['valor'] * 100)} %")
                ventana.after(200, mostrar_avance)

        def listo(ruta) -> None:
            actualizar.reemplazar_y_reiniciar(ruta)
            self.raiz.destroy()

        def fallo(error: Exception) -> None:
            ventana.destroy()
            self.avisar("No se pudo bajar la versión nueva. Revisa tu internet e intenta de nuevo.", error=True)

        mostrar_avance()
        self.tareas.lanzar(lambda: actualizar.descargar(nueva["exe"], lambda v: avance.__setitem__("valor", v)),
                           listo, fallo)

    # ------------------------------------------------------------------ ayudas

    def avisar(self, texto: str, error: bool = False) -> None:
        """Un mensaje abajo de la ventana que se va solo a los 4 segundos."""
        self.toast.configure(text=texto, bg=e.ROJO if error else e.TINTA)
        self.toast.place(relx=0.5, rely=1.0, y=-24, anchor="s")
        self.toast.lift()
        if self._toast_id is not None:
            self.raiz.after_cancel(self._toast_id)
        self._toast_id = self.raiz.after(4500, self.toast.place_forget)

    def confirmar(self, titulo: str, texto: str) -> bool:
        return messagebox.askyesno(titulo, texto, parent=self.raiz)

    def copiar(self, texto: str, aviso: str = "Copiado. Pégalo donde quieras.") -> None:
        self.raiz.clipboard_clear()
        self.raiz.clipboard_append(texto)
        self.avisar(aviso)

    def enlace_descarga(self) -> str:
        return cliente.URL_PAGINA_VERSIONES


def iniciar() -> None:
    """Abre la ventana de Join In."""
    import sys

    e.activar_nitidez()
    e.registrar_letras()
    raiz = tk.Tk(className="JoinIn")
    raiz.title("Join In")
    try:
        raiz.iconphoto(True, tk.PhotoImage(file=str(e.CARPETA_ASSETS / "icono.png")))
        if sys.platform.startswith("win"):
            raiz.iconbitmap(default=str(e.CARPETA_ASSETS / "icono.ico"))
    except tk.TclError:
        pass
    e.preparar(raiz)
    # Tamaño inicial según el zoom de la pantalla, sin pasarse del tamaño de la pantalla.
    ancho = min(e.px(1060), int(raiz.winfo_screenwidth() * 0.92))
    alto = min(e.px(760), int(raiz.winfo_screenheight() * 0.86))
    raiz.geometry(f"{ancho}x{alto}")
    raiz.minsize(min(e.px(860), ancho), min(e.px(560), alto))
    app = AppJoinIn(raiz)
    app.iniciar()
    archivo_prueba = os.environ.get("JOININ_PRUEBA_ARRANQUE")
    if archivo_prueba:  # GitHub Actions: abrir, esperar a la primera pantalla de verdad y cerrar
        _prueba_de_arranque(app, archivo_prueba)
    raiz.mainloop()


def _prueba_de_arranque(app: AppJoinIn, archivo: str, segundos: float = 90) -> None:
    limite = time.monotonic() + segundos

    def revisar() -> None:
        nombre = type(app.actual).__name__
        listo = nombre in ("PantallaIngreso", "PantallaTablero") and app.tareas.pendientes == 0
        if listo or time.monotonic() > limite:
            letras = f"{e.LETRAS.serif} / {e.LETRAS.sans}"
            with open(archivo, "w", encoding="utf-8") as salida:
                salida.write(f"{nombre if listo else 'sin respuesta: ' + nombre}\n{VERSION}\n{letras}\n{e.ESCALA}\n")
            app.raiz.after(500, app.raiz.destroy)
        else:
            app.raiz.after(300, revisar)

    app.raiz.after(300, revisar)
