"""
Recorre el prototipo haciendo clic como una persona: revisa que cada botón
lleve a la ventana que corresponde y que los que harían algo de verdad no
envíen nada.

    python prototipo/prueba_prototipo.py      (en Linux, con una pantalla: xvfb-run)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prototipo_join_in as p  # noqa: E402
import tkinter as tk  # noqa: E402

raiz = tk.Tk()
raiz.geometry("1060x760+0+0")
p.L = p.preparar_letras(raiz)
proto = p.Prototipo(raiz)


def todos(w):
    for h in w.winfo_children():
        yield h
        yield from todos(h)


def clic(texto):
    raiz.update()
    for w in todos(raiz):
        if isinstance(w, p.Boton) and w.texto == texto and w.winfo_ismapped():
            w.comando()
            raiz.update()
            return
        if isinstance(w, p.Enlace) and w.cget("text") == texto and w.winfo_ismapped():
            w.event_generate("<Button-1>")
            raiz.update()
            return
    for w in todos(raiz):  # los enlaces de la barra de arriba son etiquetas con clic
        if isinstance(w, tk.Label) and w.cget("text") == texto and w.winfo_ismapped() and w.bind("<Button-1>"):
            w.event_generate("<Button-1>")
            raiz.update()
            return
    raise AssertionError(f"no hay {texto} en ventana {proto.numero}")


proto.mostrar(1)
clic("Enviarme el código")
assert proto.numero == 1 and "Escribe tu correo" in proto.actual.error.cget("text"), "sin correo no avanza"
for malo in ("nico@gmail.com", "nico@ulagos.cl", "nico@alumnos.ulagos.cl.com", "nico perez@alumnos.ulagos.cl",
             "nicolás@alumnos.ulagos.cl", "@alumnos.ulagos.cl"):
    proto.actual.campo._entrar()
    proto.actual.campo.entrada.delete(0, "end")
    proto.actual.campo.entrada.insert(0, malo)
    clic("Enviarme el código")
    assert proto.numero == 1 and proto.actual.error.cget("text"), f"«{malo}» no debería pasar"
proto.actual.campo.entrada.delete(0, "end")
proto.actual.campo.entrada.insert(0, "Nicolas.Perez@alumnos.ulagos.cl")
pasos = [("Enviarme el código", 2), ("Cambiar el correo", 1), ("Enviarme el código", 2), ("Entrar", 3),
         ("Listo, entrar", 4), ("+  Publicar un aviso", 6), ("Publicar aviso", 7), ("Ver el aviso", 5),
         ("← Volver", 4), ("Siguiente ventana", 5), ("Ventana anterior", 4), ("Mi buzón", 8)]
for texto, destino in pasos:
    clic(texto)
    assert proto.numero == destino, (texto, proto.numero, destino)
    if destino == 2:
        assert proto.correo == "nicolas.perez@alumnos.ulagos.cl"
        assert any("nicolas.perez@alumnos.ulagos.cl" in str(w.cget("text")) for w in todos(raiz)
                   if isinstance(w, tk.Label)), "la ventana 2 muestra el correo escrito"
# una fila de aviso abre el detalle
proto.mostrar(8)
raiz.update()
fila = next(w for w in todos(raiz)
            if isinstance(w, tk.Label) and w.cget("text") == "Pichanga 7 vs 7, nos falta uno")
fila.event_generate("<Button-1>")
raiz.update()
assert proto.numero == 5
clic("Salirme")
assert proto.aviso.winfo_ismapped() and "no se envía nada" in proto.aviso.cget("text")
proto.mostrar(9)
clic("Entrar")
assert proto.numero == 10
for s in ("Denuncias", "Palabras del filtro", "Bloqueados", "Todos los avisos", "Correos en uso", "Resumen"):
    clic(s)
clic("Salir de la administración")
assert proto.numero == 4
print("OK: el prototipo navega entre sus 10 ventanas y no envía nada")
raiz.destroy()
