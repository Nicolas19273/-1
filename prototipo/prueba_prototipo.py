import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prototipo_join_in as p  # noqa: E402
import tkinter as tk  # noqa: E402

abiertos = []
p.messagebox.askyesno = lambda *a, **k: True
p.simpledialog.askstring = lambda *a, **k: "BORRAR"
p.webbrowser.open = lambda url: abiertos.append(url)

raiz = tk.Tk()
raiz.geometry("1060x760+0+0")
p.L = p.preparar_letras(raiz)
app = p.JoinIn(raiz)
d = app.datos


def todos(w):
    for h in w.winfo_children():
        yield h
        yield from todos(h)


def textos():
    raiz.update()
    return [str(w.cget("text")) for w in todos(raiz) if isinstance(w, tk.Label)] + \
        [w.texto for w in todos(raiz) if isinstance(w, p.Boton)]


def hay(texto):
    return any(texto in t for t in textos())


def clic(texto):
    raiz.update()
    for w in todos(raiz):
        if isinstance(w, (p.Boton, p.Enlace)) and (w.texto if isinstance(w, p.Boton) else w.cget("text")) == texto \
                and w.winfo_ismapped():
            w.invocar()
            raiz.update()
            return
    for w in todos(raiz):
        if isinstance(w, tk.Label) and w.cget("text") == texto and w.winfo_ismapped() and w.bind("<Button-1>"):
            w.event_generate("<Button-1>")
            raiz.update()
            return
    raise AssertionError(f"no hay «{texto}» en la ventana {app.numero}")


def toast():
    raiz.update()
    return app.mensaje.cget("text") if app.mensaje.winfo_ismapped() else ""


def abrir(titulo):
    app.abrir_aviso(next(a for a in d.avisos if a["titulo"] == titulo))
    raiz.update()


def sin_prototipo():
    malos = [t for t in textos() if "prototipo" in t.lower() or "no se envía" in t.lower()]
    assert not malos, (app.numero, malos)


app.mostrar(1)
sin_prototipo()
clic("Enviarme el código")
assert app.numero == 1 and "Escribe tu correo" in app.actual.error.cget("text")
for malo in ("nico@gmail.com", "nico@ulagos.cl", "nico@alumnos.ulagos.cl.com", "nico perez@alumnos.ulagos.cl",
             "nicolás@alumnos.ulagos.cl", "@alumnos.ulagos.cl"):
    app.actual.campo.poner(malo)
    clic("Enviarme el código")
    assert app.numero == 1 and app.actual.error.cget("text"), f"«{malo}» no debería pasar"

app.actual.campo.poner("Tomas.Diaz@alumnos.ulagos.cl")
clic("Enviarme el código")
assert app.numero == 2 and d.correo_pendiente == "tomas.diaz@alumnos.ulagos.cl"
assert hay("tomas.diaz@alumnos.ulagos.cl") and hay(d.codigo), "la ventana 2 muestra el correo y el código"
sin_prototipo()
clic("Cambiar el correo")
assert app.numero == 1 and app.actual.campo.valor == "tomas.diaz@alumnos.ulagos.cl"
clic("Enviarme el código")
clic("Mandar otro código")
assert hay(d.codigo) and "nuevo" in toast()
app.actual.campo.poner("12")
clic("Entrar")
assert app.numero == 2 and "6 números" in app.actual.error.cget("text")
app.actual.campo.poner("000000" if d.codigo != "000000" else "111111")
clic("Entrar")
assert app.numero == 2 and "Te quedan 4 intentos" in app.actual.error.cget("text")
app.actual.campo.poner(d.codigo)
clic("Entrar")
assert app.numero == 3, "un correo nuevo pide el nombre"
sin_prototipo()
app.actual.campo.poner("Juan Culiao")
clic("Listo, entrar")
assert app.numero == 3 and "inapropiadas" in app.actual.error.cget("text")
assert d.bloqueados and d.bloqueados[0]["campo"] == "Nombre"
app.actual.campo.poner("tomás díaz")
clic("Listo, entrar")
assert app.numero == 4 and d.usuario["nombre"] == "Tomás Díaz"
assert hay("Tomás  ▾") and "Tomás" in toast()
assert any(c["correo"] == "tomas.diaz@alumnos.ulagos.cl" for c in d.correos)
sin_prototipo()

clic("Juegos de mesa (1)")
assert hay("Catan y Dixit en la sala de estudiantes") and not hay("3 vs 3 en el gimnasio")
app.mostrar(8)
app.mostrar(4)
assert not hay("3 vs 3 en el gimnasio"), "el filtro se recuerda al volver"
clic("Todos (6)")
assert hay("3 vs 3 en el gimnasio")

fila = next(w for w in todos(raiz) if isinstance(w, tk.Label) and w.cget("text") == "3 vs 3 en el gimnasio")
fila.event_generate("<Button-1>")
raiz.update()
assert app.numero == 5 and hay("3 vs 3 en el gimnasio")
sin_prototipo()
basquet = d.aviso(app.aviso_id)
clic("Me sumo")
assert d.me_uni(basquet) and p.libres(basquet) == 1 and "te sumaste" in toast()
assert hay("Tomás Díaz (tú)") and hay("Salirme")
clic("Copiar invitación")
assert "3 vs 3 en el gimnasio" in raiz.clipboard_get() and "Falta 1 persona" in raiz.clipboard_get()
clic("Cómo llegar")
assert abiertos and "Gimnasio+universitario+ULagos" in abiertos[-1]
app.actual.campo.poner("¿Hay que llevar balón?")
clic("Comentar")
assert basquet["comentarios"][-1]["texto"] == "¿Hay que llevar balón?" and hay("Comentarios (1)")
app.actual.campo.poner("que mierda de hora")
clic("Comentar")
assert len(basquet["comentarios"]) == 1 and "inapropiadas" in toast() and d.bloqueados[0]["campo"] == "Comentario"
clic("Borrar")
assert not basquet["comentarios"]
clic("Salirme")
assert not d.me_uni(basquet) and hay("Me sumo")
clic("Denunciar este aviso")
ventana = next(w for w in raiz.winfo_children() if isinstance(w, tk.Toplevel))
ventana.motivo.set(p.MOTIVOS[1])
clic("Enviar denuncia")
assert basquet["denuncias"][-1]["motivo"] == p.MOTIVOS[1] and "revisar" in toast()
clic("Denunciar este aviso")
assert "Ya denunciaste" in toast()
clic("← Volver a los avisos")
assert app.numero == 4

clic("+  Publicar un aviso")
assert app.numero == 6
sin_prototipo()
v = app.actual
clic("Publicar aviso")
assert app.numero == 6 and "título" in v.error.cget("text")
v.campo_titulo.poner("Taca taca en el casino")
clic("Publicar aviso")
assert "dónde" in v.error.cget("text")
v.lugar.poner("biblioteca chuyaca")
clic("Buscar lugar")
clic("Biblioteca Campus Chuyaca")
assert v.lugar.valor == "Biblioteca Campus Chuyaca" and hay("Lugar encontrado: Av. Fuchslocher 1305, Osorno")
clic("Otro")
v.dia.current(2)
v.hora.set("18:30")
for _ in range(2):
    v.actuales.mas.invocar()
v.necesarias.poner(3)
v.cambio_personas()
assert v.necesarias.valor == 4 and hay("Falta 1 persona"), "necesitamos siempre queda sobre los que ya son"
clic("Con costo")
v.valor.poner("abc")
clic("Publicar aviso")
assert "solo números" in v.error.cget("text")
v.valor.poner("99.000")
clic("Publicar aviso")
assert "máximo" in v.error.cget("text")
v.valor.poner("1.000")
v.previa()
assert hay("Taca taca en el casino") and hay("$1.000 por persona")
v.detalles.poner("Perdedor paga las bebidas.")
clic("48 horas")
clic("Publicar aviso")
assert app.numero == 7
nuevo = d.aviso(app.ultimo_publicado)
assert nuevo["titulo"] == "Taca taca en el casino" and nuevo["valor"] == 1000 and nuevo["categoria"] == "Otro"
assert nuevo["van"] == 3 and nuevo["total"] == 4 and nuevo["duracion"] == 48 and d.es_mio(nuevo)
sin_prototipo()
clic("Ver el aviso")
assert app.numero == 5 and hay("Taca taca en el casino") and hay("Eliminar aviso") and hay("Tomás Díaz (tú), organiza")
app.mostrar(8)
assert hay("Me sumé (0)") and hay("Organizo (1)")
clic("Organizo (1)")
assert hay("Taca taca en el casino") and hay("Buscando gente")
sin_prototipo()
app.mostrar(4)
app.mostrar(8)
assert hay("Taca taca en el casino"), "la pestaña del buzón se recuerda"
abrir("Taca taca en el casino")
assert hay("← Volver a Mi buzón")
clic("Eliminar aviso")
assert nuevo["cancelado"] and hay("Este aviso se canceló")
clic("← Volver a Mi buzón")
assert app.numero == 8 and hay("Se canceló")

app.mostrar(10)
assert app.numero == 9, "sin clave no se entra al panel"
sin_prototipo()
clic("Entrar")
assert "Escribe la clave" in app.actual.error.cget("text")
app.actual.campo.poner("hola")
clic("Entrar")
assert app.numero == 9 and "Te quedan 4 intentos" in app.actual.error.cget("text")
app.actual.campo.poner(p.CLAVE_ADMIN)
clic("Entrar")
assert app.numero == 10 and d.es_admin
sin_prototipo()
assert hay("textos frenados por el filtro") and hay("estudiantes con cuenta")

clic("Palabras del filtro")
sin_prototipo()
assert hay("Palabras agregadas (0)")
clic("Agregar a la lista")
assert "Escribe la palabra" in app.actual.error_regla.cget("text")
app.actual.campos[0].poner("Pico")
app.actual.campos[1].poner("chupa, mi")
app.actual.campos[2].poner("hora pico, y pico")
clic("Agregar a la lista")
assert d.reglas == [{"palabra": "pico", "cerca": ["chupa", "mi"], "excepto": ["hora pico", "y pico"]}]
assert hay("Palabras agregadas (1)") and hay("Solo cerca de: chupa, mi. Menos en: hora pico, y pico.")
app.actual.campos[0].poner("sapo")
clic("Agregar a la lista")
app.actual.campos[0].poner("SAPO")
clic("Agregar a la lista")
assert "ya está" in app.actual.error_regla.cget("text") and len(d.reglas) == 2
assert hay("Palabras agregadas (2)") and hay("Se bloquea siempre.")
for prueba, bloquea in (("chupa el pico", True), ("llegamos en hora pico", False), ("son las 3 y pico", False),
                        ("el pico del cerro", False), ("Eres un SAPO", True), ("partido mañana", False)):
    app.actual.prueba.poner(prueba)
    clic("Probar")
    assert ("Se bloquearía" in app.actual.resultado.cget("text")) == bloquea, prueba
assert d.inapropiadas("Sapo") == ["sapo"]

app.mostrar(6)
app.actual.campo_titulo.poner("Ven, chupa el pico")
app.actual.lugar.poner("Plaza de Armas")
clic("Publicar aviso")
assert app.numero == 6 and "«pico»" in app.actual.error.cget("text")
assert d.bloqueados[0]["campo"] == "Título" and d.bloqueados[0]["palabras"] == ["pico"]
app.mostrar(10)
assert hay("Palabras agregadas (2)"), "el panel vuelve a la sección donde estaba"
clic("Quitar")
assert [r["palabra"] for r in d.reglas] == ["sapo"] and hay("Palabras agregadas (1)")

clic("Bloqueados")
sin_prototipo()
assert hay("Título de Tomás Díaz") and hay("Ven, chupa el pico") and hay("Nombre de tomas.diaz@alumnos.ulagos.cl")
clic("Borrar el registro")
assert not d.bloqueados and hay("Nada bloqueado")

clic("Denuncias (2)")
sin_prototipo()
calculo = next(a for a in d.avisos if a["titulo"] == "Junta de estudio: Cálculo II")
assert hay("Ya hay otro igual")
botones = [w for w in todos(raiz) if isinstance(w, p.Boton) and w.texto == "Está bien, descartar denuncias"]
botones[0].invocar()
raiz.update()
assert not calculo["denuncias"] and hay("Denuncias (1)")
clic("Sacar de la lista")
assert basquet["cancelado"] and hay("No hay denuncias por revisar")

clic("Todos los avisos")
sin_prototipo()
clic("Cancelados (2)")
assert hay("Taca taca en el casino") and hay("3 vs 3 en el gimnasio") and not hay("Salida al Volcán Osorno")
clic("Todos (7)")
antes = len(d.avisos)
next(w for w in todos(raiz) if isinstance(w, p.Enlace) and w.cget("text") == "Borrar para siempre").invocar()
raiz.update()
assert len(d.avisos) == antes - 1 and hay("Todos (6)")
abrir("Catan y Dixit en la sala de estudiantes")
assert hay("← Volver a la administración") and hay("Borrar"), "en el panel se ven los comentarios para borrar"
clic("← Volver a la administración")
assert app.numero == 10
clic("Borrar todos")
assert not d.avisos and "Se borraron 6 avisos" in toast()

clic("Correos en uso")
sin_prototipo()
assert hay("Tomás Díaz (tú)") and hay("camila.rojas@alumnos.ulagos.cl")
camila = next(c for c in d.correos if c["nombre"] == "Camila Rojas")
for w in todos(raiz):
    if isinstance(w, p.Boton) and w.texto == "Liberar" and camila["correo"] in str(
            [x.cget("text") for x in todos(w.master) if isinstance(x, tk.Label)]):
        w.invocar()
        break
raiz.update()
assert camila not in d.correos and "camila.rojas" in toast()

clic("Resumen")
clic("Salir de la administración")
assert app.numero == 4 and not d.es_admin and hay("No hay avisos abiertos")
clic("Publicar un aviso")
assert app.numero == 6
clic("Cancelar")
assert app.numero == 4

app.mostrar(10)
app.actual.campo.poner(p.CLAVE_ADMIN)
clic("Entrar")
clic("Correos en uso")
yo = next(c for c in d.correos if c["correo"] == d.usuario["correo"])
for w in todos(raiz):
    if isinstance(w, p.Boton) and w.texto == "Liberar" and "Tomás Díaz (tú)" in str(
            [x.cget("text") for x in todos(w.master) if isinstance(x, tk.Label)]):
        w.invocar()
        break
raiz.update()
assert app.numero == 1 and d.usuario is None and yo not in d.correos

app.actual.campo.poner("nicolas.perez@alumnos.ulagos.cl")
clic("Enviarme el código")
app.actual.campo.poner(d.codigo)
clic("Entrar")
assert app.numero == 4 and d.usuario["nombre"] == "Nicolás Pérez", "un correo conocido entra sin pedir el nombre"
app.cerrar_sesion()
assert app.numero == 1 and d.usuario is None
app.mostrar(8)
assert app.numero == 1, "sin sesión todo vuelve al ingreso"

print("OK: las 10 ventanas funcionan: ingreso con código, avisos, sumarse, comentar, denunciar, publicar, "
      "buzón y administración con su lista de palabras")
raiz.destroy()
