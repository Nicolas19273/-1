"""
Prueba el programa de escritorio de punta a punta: abre las ventanas de
verdad (Tkinter), escribe en los campos y hace clic como una persona, contra
un servidor de Join In que corre en este computador (servidor_prueba.py:
base SQLite nueva, sin enviar correos).

    python escritorio/pruebas/test_escritorio.py

En Linux necesita una pantalla: en GitHub corre con xvfb-run.
"""

from __future__ import annotations

import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import traceback
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from joinin import app as modulo_app  # noqa: E402
from joinin import componentes as c  # noqa: E402
from joinin import estilo as e  # noqa: E402
from joinin import formato as f  # noqa: E402
from joinin.app import ToquesSecretos  # noqa: E402
from joinin.pantallas import admin as pantalla_admin  # noqa: E402
from joinin.sesion import Sesion  # noqa: E402

CLAVE = "clave-de-prueba-escritorio"
PYTHON_SERVIDOR = os.environ.get("PYTHON_SERVIDOR", sys.executable)

# Un error dentro de una ventana (que Tkinter solo imprimiría) hace fallar la prueba.
ERRORES: list[str] = []
_imprimir_original = traceback.print_exc


def _anotar_error(*args, **kwargs) -> None:
    ERRORES.append(traceback.format_exc())
    _imprimir_original(*args, **kwargs)


traceback.print_exc = _anotar_error
tk.Tk.report_callback_exception = lambda self, *info: ERRORES.append("".join(traceback.format_exception(*info)))


# ----------------------------------------------------------------------------- servidor


def levantar_servidor() -> tuple[subprocess.Popen, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        puerto = s.getsockname()[1]
    proceso = subprocess.Popen([PYTHON_SERVIDOR, str(AQUI / "servidor_prueba.py"), str(puerto), CLAVE],
                               stdout=subprocess.PIPE, text=True)
    linea = proceso.stdout.readline()
    assert linea.startswith("LISTO"), f"el servidor de prueba no partió: {linea!r}"
    return proceso, f"http://127.0.0.1:{puerto}"


class Otra:
    """Otra persona que usa Join In (directo por la API), para ver lo que pasa en el programa."""

    def __init__(self, base: str, nombre: str, correo: str):
        self.base = base
        self.token = secrets.token_hex(16)
        codigo = self.post("/api/ingreso/codigo", {"correo": correo})["codigo_prueba"]
        self.post("/api/ingreso/verificar", {"correo": correo, "codigo": codigo})
        self.post("/api/ingreso/registrar", {"correo": correo, "nombre": nombre})

    def post(self, ruta: str, cuerpo: dict) -> dict:
        pedido = urllib.request.Request(self.base + ruta, data=json.dumps(cuerpo).encode(), method="POST",
                                        headers={"Authorization": f"Bearer {self.token}",
                                                 "Content-Type": "application/json"})
        with urllib.request.urlopen(pedido, timeout=30) as respuesta:
            return json.loads(respuesta.read())


# ----------------------------------------------------------------------------- ayudas para la ventana


def esperar(app, segundos: float = 30) -> None:
    limite = time.monotonic() + segundos
    while time.monotonic() < limite:
        app.raiz.update()
        if app.tareas.pendientes == 0:
            for _ in range(4):
                app.raiz.update()
                time.sleep(0.02)
            if app.tareas.pendientes == 0:
                return
        time.sleep(0.02)
    raise AssertionError("la ventana no terminó de cargar")


def widgets(raiz: tk.Misc):
    for hijo in raiz.winfo_children():
        yield hijo
        yield from widgets(hijo)


def visible(w: tk.Misc) -> bool:
    try:
        return bool(w.winfo_ismapped()) or isinstance(w, tk.Toplevel)
    except tk.TclError:
        return False


def textos(app) -> list[str]:
    app.raiz.update()
    salida = []
    for w in widgets(app.raiz):
        if not visible(w):
            continue
        if isinstance(w, (c.Boton, c.Enlace)):
            salida.append(w.texto)
        elif isinstance(w, tk.Label):
            salida.append(str(w.cget("text")))
        elif isinstance(w, c.Campo):
            salida.append(w.valor)
    return salida


def hay(app, trozo: str) -> bool:
    return any(trozo in t for t in textos(app))


def tocar(app, texto: str, esperar_respuesta: bool = True) -> None:
    """Hace clic en el botón o enlace visible con ese texto exacto."""
    app.raiz.update()
    candidatos = [w for w in widgets(app.raiz) if isinstance(w, (c.Boton, c.Enlace)) and w.texto == texto
                  and visible(w)]
    assert candidatos, f"no hay un botón «{texto}» en pantalla. Se ve: {textos(app)[:60]}"
    candidatos[-1].invocar()
    if esperar_respuesta:
        esperar(app)
    else:
        app.raiz.update()


def abrir_aviso(app, titulo: str) -> None:
    filas = [w for w in widgets(app.raiz) if isinstance(w, c.FilaAviso) and w.aviso["titulo"] == titulo
             and visible(w)]
    assert filas, f"no está el aviso «{titulo}» en la lista"
    filas[0].abrir()
    esperar(app)


def campo(app, indice: int = 0) -> c.Campo:
    return [w for w in widgets(app.raiz) if isinstance(w, c.Campo) and visible(w)][indice]


def pantalla(app) -> str:
    return type(app.actual).__name__


def nueva_app(base: str, sesion: Sesion) -> modulo_app.AppJoinIn:
    raiz = tk.Tk(className="JoinIn")
    raiz.geometry("1060x760+0+0")
    e.preparar(raiz)
    abiertos: list[str] = []
    app = modulo_app.AppJoinIn(raiz, url=base, sesion=sesion, abrir_web=abiertos.append,
                               buscar_version=lambda: {"version": "99.0.0", "pagina": "https://ejemplo", "exe": None})
    app.abiertos = abiertos
    app.confirmar = lambda titulo, texto: True
    app.iniciar()
    esperar(app)
    return app


# ----------------------------------------------------------------------------- la prueba


def main() -> None:
    e.registrar_letras()
    proceso, base = levantar_servidor()
    try:
        probar(base)
    finally:
        proceso.terminate()
    assert not ERRORES, "hubo errores dentro de las ventanas:\n" + "\n".join(ERRORES)
    print("OK: programa de escritorio de punta a punta (ingreso, avisos, crear, buzón, comentarios, "
          "denuncias, administración)")


def probar(base: str) -> None:
    # Cinco clics en menos de 3 segundos (con un reloj de mentira).
    llamadas = []
    reloj = iter([0, 0.5, 1, 1.5, 2.9, 10, 10.2])
    secreto = ToquesSecretos(lambda: llamadas.append(1), reloj=lambda: next(reloj))
    for _ in range(5):
        secreto.tocar()
    assert llamadas == [1], "cinco clics seguidos abren la administración"
    secreto.tocar()
    secreto.tocar()
    assert llamadas == [1], "dos clics sueltos no la abren"

    camila = Otra(base, "Camila Rojas", "camila.rojas@alumnos.ulagos.cl")
    otra = Otra(base, "Diego Muñoz", "diego.munoz@alumnos.ulagos.cl")
    inicio = (datetime.now() + timedelta(hours=5)).replace(microsecond=0).isoformat()
    pichanga = camila.post("/api/avisos", {
        "titulo": "Pichanga 7 vs 7, nos falta uno", "categoria": "futbol", "lugar": "Cancha Chuyaca",
        "inicio_evento": inicio, "personas_actuales": 5, "personas_necesarias": 7, "duracion_horas": 24,
        "valor": 1500, "descripcion": "Traer polera oscura.",
    })["aviso"]["id"]

    carpeta = Path(tempfile.mkdtemp(prefix="joinin-prueba-sesion-"))
    sesion = Sesion(carpeta)
    app = nueva_app(base, sesion)

    # ---------------------------------------------------------------- ingreso
    assert pantalla(app) == "PantallaIngreso", pantalla(app)
    assert hay(app, "Entra con tu correo de la U")
    tocar(app, "Enviarme el código", esperar_respuesta=False)
    assert hay(app, "Escribe tu correo institucional."), "sin correo no se pide código"
    campo(app).poner("nicolas@gmail.com")
    tocar(app, "Enviarme el código")
    assert any("alumnos.ulagos.cl" in t for t in textos(app)), "solo correos de la U"
    campo(app).poner("Nicolas.Perez@alumnos.ulagos.cl")
    tocar(app, "Enviarme el código")
    assert hay(app, "Revisa tu correo") and hay(app, "nicolas.perez@alumnos.ulagos.cl")
    nota = next(t for t in textos(app) if "tu código es" in t)
    codigo = nota.rsplit(" ", 1)[1].strip(".")
    campo(app).poner("000000" if codigo != "000000" else "111111")
    tocar(app, "Entrar")
    assert hay(app, "no es correcto"), "código malo"
    campo(app).poner(codigo)
    tocar(app, "Entrar")
    assert hay(app, "¿Cómo te llamas?")
    campo(app).poner("Nicolás Pérez")
    tocar(app, "Listo, entrar")
    assert pantalla(app) == "PantallaTablero", pantalla(app)
    assert app.nombre == "Nicolás Pérez" and app.encabezado.cuenta.cget("text").startswith("Nicolás")
    assert hay(app, "Hay 1 aviso abierto")
    assert sesion.datos.get("token") and (carpeta / "sesion.json").exists(), "la sesión queda guardada"

    # La versión del código es «dev»: no se ofrece actualizar.
    assert not app.barra_version.winfo_ismapped()

    # ---------------------------------------------------------------- tablero y aviso ajeno
    assert hay(app, "Faltan 2"), "la fila dice cuántos faltan"
    assert hay(app, "Todos (1)") and hay(app, "Fútbol (1)")
    abrir_aviso(app, "Pichanga 7 vs 7, nos falta uno")
    assert pantalla(app) == "PantallaAviso"
    assert hay(app, "Faltan 2 personas") and hay(app, "Camila Rojas, organiza") and hay(app, "$1.500 por persona")
    assert hay(app, "4 personas que vienen con Camila") and hay(app, "Traer polera oscura.")
    tocar(app, "Cómo llegar")
    assert app.abiertos and "google.com/maps" in app.abiertos[-1]
    tocar(app, "Me sumo")
    assert hay(app, "Ya estás dentro") and hay(app, "Nicolás Pérez (tú)") and hay(app, "Falta 1 persona")
    tocar(app, "Copiar invitación", esperar_respuesta=False)
    copiado = app.raiz.clipboard_get()
    assert "Pichanga 7 vs 7" in copiado and "Falta 1 persona" in copiado and "·" not in copiado
    tocar(app, "Salirme")
    assert hay(app, "Me sumo") and hay(app, "Faltan 2 personas")
    tocar(app, "Me sumo")

    # comentarios
    tocar(app, "Comentar", esperar_respuesta=False)
    assert hay(app, "Escribe algo antes de comentar.")
    area = [w for w in widgets(app.raiz) if isinstance(w, c.AreaTexto) and visible(w)][-1]
    area.poner("Llevo pelota, nos vemos allá.")
    tocar(app, "Comentar")
    assert hay(app, "Llevo pelota, nos vemos allá.") and hay(app, "Comentarios (1)")
    camila.post(f"/api/avisos/{pichanga}/comentarios", {"texto": "¡Buena! Gracias."})
    app.actual.cargar()
    esperar(app)
    assert hay(app, "¡Buena! Gracias.") and hay(app, "organiza")
    borrar = [w for w in widgets(app.raiz) if isinstance(w, c.Enlace) and w.texto == "Borrar" and visible(w)]
    assert len(borrar) == 1, "solo puedo borrar mi comentario"
    borrar[0].invocar()
    esperar(app)
    assert not hay(app, "Llevo pelota") and hay(app, "Comentarios (1)")

    # denunciar (ventana aparte)
    tocar(app, "Denunciar este aviso", esperar_respuesta=False)
    ventana = next(w for w in app.raiz.winfo_children() if isinstance(w, tk.Toplevel))
    ventana.grab_release()
    boton = next(w for w in widgets(ventana) if isinstance(w, c.Boton) and w.texto == "Enviar denuncia")
    boton.invocar()
    esperar(app)
    assert not ventana.winfo_exists() and hay(app, "Gracias. La administración va a revisar el aviso.")

    tocar(app, "← Volver")
    assert pantalla(app) == "PantallaTablero"

    # ---------------------------------------------------------------- publicar
    app.encabezado.publicar.invocar()
    esperar(app)
    assert pantalla(app) == "PantallaCrear"
    crear = app.actual
    assert hay(app, "Así se verá en la lista") and hay(app, "Faltan 3 personas")
    crear.elegir_categoria("juegos_mesa")
    crear.campo_titulo.poner("Catan conchetumare")
    crear.revisar(crear.campo_titulo.valor, crear.error_titulo, "El título")
    esperar(app)
    assert "palabras inapropiadas" in crear.error_titulo.cget("text"), "el filtro avisa mientras se escribe"
    crear.campo_lugar.poner("Sala de estudiantes")
    crear.necesarias.mover(2)
    tocar(app, "Publicar aviso")
    assert "palabras inapropiadas" in crear.texto_error.cget("text"), "el servidor no deja publicarlo"
    assert pantalla(app) == "PantallaCrear"
    crear.campo_titulo.poner("Catan y Dixit en la sala")
    crear.campo_lugar.poner("cancha")
    crear.buscar_lugar()
    esperar(app)
    assert hay(app, "Datos de mapas © OpenStreetMap")
    tocar(app, "Cancha sintética Campus Chuyaca")
    assert crear.lat is not None and hay(app, "Ubicación marcada en el mapa")
    crear.elegir_costo(True)
    crear.campo_valor.poner("2.000")
    crear.elegir_duracion(48)
    app.raiz.update()
    time.sleep(0.2)
    app.raiz.update()
    assert hay(app, "Catan y Dixit en la sala") and hay(app, "$2.000 por persona"), "la vista previa se actualiza"
    tocar(app, "Publicar aviso")
    assert hay(app, "¡Listo, tu aviso está publicado!"), textos(app)[:40]
    tocar(app, "Ver el aviso")
    assert pantalla(app) == "PantallaAviso" and hay(app, "Este aviso es tuyo") and hay(app, "Faltan 5 personas")
    mio = app.actual.aviso_id
    otra.post(f"/api/avisos/{mio}/unirse", {})
    app.actual.cargar()
    esperar(app)
    assert hay(app, "Diego Muñoz") and hay(app, "Faltan 4 personas")

    # ---------------------------------------------------------------- buzón
    app.ir_a_seccion("buzon")
    esperar(app)
    assert pantalla(app) == "PantallaBuzon" and hay(app, "Me sumé (1)") and hay(app, "Organizo (1)")
    assert hay(app, "Estás anotado: todavía falta 1 persona")
    tocar(app, "Organizo (1)", esperar_respuesta=False)
    assert hay(app, "Catan y Dixit en la sala") and hay(app, "Buscando gente: cierra en")
    abrir_aviso(app, "Catan y Dixit en la sala")
    tocar(app, "Eliminar aviso")
    assert hay(app, "Eliminaste el aviso.")
    app.ir_a_seccion("avisos")
    esperar(app)
    assert not hay(app, "Catan y Dixit en la sala"), "el aviso eliminado sale de la lista"

    # ---------------------------------------------------------------- administración
    app.ir_a_admin()
    esperar(app)
    assert pantalla(app) == "PantallaClaveAdmin"
    campo(app).poner("clave-mala")
    tocar(app, "Entrar")
    assert pantalla(app) == "PantallaClaveAdmin" and any("incorrecta" in t.lower() or "clave" in t.lower()
                                                          for t in textos(app))
    campo(app).poner(CLAVE)
    tocar(app, "Entrar")
    assert pantalla(app) == "PantallaAdmin" and app.es_admin and hay(app, "avisos abiertos ahora")
    menu = app.menu_cuenta()
    etiquetas = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
                 if menu.type(i) == "command"]
    assert "Administración" in etiquetas and "Cerrar sesión" in etiquetas
    for seccion, esperado in (("denuncias", "Pichanga 7 vs 7"), ("palabras", "Reglas propias (0)"),
                              ("bloqueados", "Catan conchetumare"), ("avisos", "Todos (2)"),
                              ("correos", "nicolas.perez@alumnos.ulagos.cl")):
        app.actual.ir_a(seccion)
        esperar(app)
        assert hay(app, esperado), f"{seccion}: no se ve «{esperado}»"
    app.actual.ir_a("palabras")
    esperar(app)
    campos = [w for w in widgets(app.raiz) if isinstance(w, c.Campo) and visible(w)]
    campos[0].poner("zapallo")
    campos[1].poner("eres, tu")
    tocar(app, "Agregar regla")
    assert hay(app, "Reglas propias (1)") and hay(app, "zapallo")
    campos = [w for w in widgets(app.raiz) if isinstance(w, c.Campo) and visible(w)]
    campos[3].poner("eres un zapallo")
    tocar(app, "Probar")
    assert hay(app, "Se bloquearía por: «zapallo»")
    app.actual.ir_a("denuncias")
    esperar(app)
    tocar(app, "Está bien, descartar denuncias")
    assert hay(app, "No hay denuncias por revisar")
    app.actual.ir_a("correos")
    esperar(app)
    liberar = [w for w in widgets(app.raiz) if isinstance(w, c.Boton) and w.texto == "Liberar" and visible(w)]
    assert len(liberar) == 3
    pantalla_admin.simpledialog.askstring = lambda *a, **k: "BORRAR"
    app.actual.ir_a("avisos")
    esperar(app)
    tocar(app, "Borrar todos")
    assert hay(app, "No hay avisos aquí") or hay(app, "Todos (0)")
    tocar(app, "Salir de la administración")
    assert not app.es_admin and pantalla(app) == "PantallaTablero"

    # ---------------------------------------------------------------- cerrar sesión y volver a abrir
    app.cerrar_sesion()
    esperar(app)
    assert pantalla(app) == "PantallaIngreso"
    app.raiz.destroy()
    app = nueva_app(base, Sesion(carpeta))
    assert pantalla(app) == "PantallaIngreso", "sin sesión, el programa pide el correo de nuevo"
    app.raiz.destroy()

    # Formatos sueltos
    ahora = f.ahora()
    assert f.texto_faltan(1) == "Falta 1 persona" and f.texto_faltan(0) == "Grupo completo"
    assert f.texto_valor(2000) == "$2.000 por persona"
    assert f.texto_fecha_evento(ahora, ahora).startswith("Hoy, ")


if __name__ == "__main__":
    main()
