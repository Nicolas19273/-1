"""
Saca fotos de las ventanas del programa con datos de ejemplo, para revisar
cómo se ven sin hacer clic a mano.

    python escritorio/pruebas/capturas.py CARPETA [pantalla ...]

Levanta un servidor de prueba (servidor_prueba.py), lo llena con sembrar.py,
abre el programa y va pasando por las pantallas. Si se nombran pantallas, solo
saca esas (ingreso, tablero, aviso, aviso_unirse, aviso_mio, crear, crear_lleno,
buzon, buzon_organizo, admin_clave, admin, admin_denuncias, admin_palabras,
admin_avisos, admin_correos).

En Linux hace falta una pantalla (por ejemplo, Xvfb con DISPLAY=:77).
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from joinin import app as modulo_app  # noqa: E402
from joinin import estilo as e  # noqa: E402
from joinin.sesion import Sesion  # noqa: E402

CLAVE = "clave-capturas"
ANCHO, ALTO = 1060, 760
PYTHON_SERVIDOR = os.environ.get("PYTHON_SERVIDOR", sys.executable)


def puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def levantar_servidor() -> tuple[subprocess.Popen, str]:
    puerto = puerto_libre()
    proceso = subprocess.Popen([PYTHON_SERVIDOR, str(AQUI / "servidor_prueba.py"), str(puerto), CLAVE],
                               stdout=subprocess.PIPE, text=True)
    linea = proceso.stdout.readline()
    assert linea.startswith("LISTO"), f"el servidor de prueba no partió: {linea!r}"
    return proceso, f"http://127.0.0.1:{puerto}"


def sembrar(base: str) -> dict:
    salida = subprocess.run([PYTHON_SERVIDOR, str(AQUI / "sembrar.py"), base, CLAVE], capture_output=True,
                            text=True, check=True).stdout
    return json.loads(salida.strip().splitlines()[-1])


def foto(raiz: tk.Tk, ruta: Path) -> None:
    """Guarda lo que muestra la ventana."""
    for _ in range(6):
        raiz.update()
        time.sleep(0.05)
    x, y, w, h = raiz.winfo_rootx(), raiz.winfo_rooty(), raiz.winfo_width(), raiz.winfo_height()
    try:
        from PIL import ImageGrab

        ImageGrab.grab(bbox=(x, y, x + w, y + h), xdisplay=os.environ.get("DISPLAY") if sys.platform.startswith(
            "linux") else None).save(ruta)
    except Exception:
        if shutil.which("import"):
            subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", str(ruta)], check=True)
        else:
            raise
    print(f"foto: {ruta.name}", flush=True)


def esperar(raiz: tk.Tk, app, condicion=None, segundos: float = 20) -> None:
    """Deja correr la ventana hasta que terminen los pedidos al servidor (o se cumpla la condición)."""
    limite = time.monotonic() + segundos
    time.sleep(0.05)
    while time.monotonic() < limite:
        raiz.update()
        listo = app.tareas.pendientes == 0 and (condicion is None or condicion())
        if listo:
            for _ in range(5):
                raiz.update()
                time.sleep(0.03)
            if app.tareas.pendientes == 0:
                return
        time.sleep(0.03)
    raise TimeoutError("la ventana no terminó de cargar")


def abrir(base: str, token: str | None) -> tuple[tk.Tk, modulo_app.AppJoinIn]:
    carpeta = Path(tempfile.mkdtemp(prefix="joinin-sesion-"))
    sesion = Sesion(carpeta)
    if token:
        sesion.datos["token"] = token
        sesion.guardar()
    raiz = tk.Tk(className="JoinIn")
    e.preparar(raiz)
    raiz.geometry(f"{e.px(ANCHO)}x{e.px(ALTO)}+0+0")
    app = modulo_app.AppJoinIn(raiz, url=base, sesion=sesion, abrir_web=lambda url: None,
                               buscar_version=lambda: None)
    app.iniciar()
    esperar(raiz, app)
    return raiz, app


def main() -> None:
    salida = Path(sys.argv[1] if len(sys.argv) > 1 else "capturas")
    salida.mkdir(parents=True, exist_ok=True)
    pedidas = set(sys.argv[2:])

    def quiero(nombre: str) -> bool:
        return not pedidas or nombre in pedidas

    e.registrar_letras()
    servidor, base = levantar_servidor()
    try:
        semilla = sembrar(base)
        if quiero("ingreso"):
            raiz, app = abrir(base, None)
            foto(raiz, salida / "ingreso.png")
            raiz.destroy()

        raiz, app = abrir(base, semilla["token"])
        from joinin.pantallas.aviso import PantallaAviso
        from joinin.pantallas.buzon import PantallaBuzon
        from joinin.pantallas.crear import PantallaCrear

        if quiero("tablero"):
            foto(raiz, salida / "tablero.png")
        for nombre, clave in (("aviso", "pichanga"), ("aviso_unirse", "catan"), ("aviso_mio", "mio")):
            if quiero(nombre):
                app.ir(PantallaAviso, aviso_id=semilla["avisos"][clave])
                esperar(raiz, app)
                foto(raiz, salida / f"{nombre}.png")
                app.volver()
                esperar(raiz, app)
        if quiero("crear") or quiero("crear_lleno"):
            pantalla = app.ir(PantallaCrear)
            esperar(raiz, app)
            if quiero("crear"):
                foto(raiz, salida / "crear.png")
            if quiero("crear_lleno") and hasattr(pantalla, "llenar_ejemplo"):
                pantalla.llenar_ejemplo()
                esperar(raiz, app)
                pantalla.pagina.lienzo.yview_moveto(1.0)
                foto(raiz, salida / "crear_lleno.png")
            app.volver()
            esperar(raiz, app)
        if quiero("buzon") or quiero("buzon_organizo"):
            pantalla = app.ir(PantallaBuzon)
            esperar(raiz, app)
            if quiero("buzon"):
                foto(raiz, salida / "buzon.png")
            if quiero("buzon_organizo") and hasattr(pantalla, "cambiar"):
                pantalla.cambiar("organizo")
                esperar(raiz, app)
                foto(raiz, salida / "buzon_organizo.png")
        admin = [n for n in ("admin", "admin_denuncias", "admin_palabras", "admin_avisos", "admin_correos")
                 if quiero(n)]
        if admin:
            from joinin.pantallas.admin import PantallaAdmin

            for nombre in admin:
                seccion = nombre.split("_", 1)[1] if "_" in nombre else "resumen"
                app.empezar_en(PantallaAdmin, seccion=seccion)
                esperar(raiz, app)
                foto(raiz, salida / f"{nombre}.png")
        raiz.destroy()
        if quiero("admin_clave"):
            raiz, app = abrir(base, None)
            from joinin.pantallas.admin import PantallaClaveAdmin

            app.ir(PantallaClaveAdmin)
            esperar(raiz, app)
            foto(raiz, salida / "admin_clave.png")
            raiz.destroy()
    finally:
        servidor.terminate()


if __name__ == "__main__":
    main()
