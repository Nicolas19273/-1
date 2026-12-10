import os
import socket
import tkinter as tk
import zlib
from tkinter import ttk

AVISOS = [
    ("Pichanga 7 vs 7", "Hoy 20:30", "Cancha Campus Chuyaca", 1),
    ("Catan y Dixit", "Mañana 18:00", "Sala de estudiantes", 3),
    ("Estudio de Cálculo II", "Mañana 16:00", "Biblioteca Chuyaca", 2),
    ("3 vs 3 de básquetbol", "Mañana 19:00", "Gimnasio ULagos", 2),
]
buzon = []
palabras = []
usuario = {"nombre": "Estudiante", "correo": None}
admin = {"candado": None}
PUERTO_ADMIN = 50777
correo_activo = {"correo": None, "candado": None}
ARCHIVO_CORREOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "correos_registrados.txt")


def tomar_admin():
    candado = socket.socket()
    try:
        candado.bind(("127.0.0.1", PUERTO_ADMIN))
    except OSError:
        candado.close()
        return False
    admin["candado"] = candado
    return True


def soltar_admin():
    if admin["candado"]:
        admin["candado"].close()
        admin["candado"] = None


def hay_otro_admin():
    if admin["candado"]:
        return False
    if tomar_admin():
        soltar_admin()
        return False
    return True


def puerto_de(correo):
    return 51000 + zlib.crc32(correo.encode()) % 10000


def tomar_correo(correo):
    if correo_activo["correo"] == correo:
        return True
    soltar_correo()
    candado = socket.socket()
    try:
        candado.bind(("127.0.0.1", puerto_de(correo)))
    except OSError:
        candado.close()
        return False
    correo_activo["correo"] = correo
    correo_activo["candado"] = candado
    return True


def soltar_correo():
    if correo_activo["candado"]:
        correo_activo["candado"].close()
    correo_activo["correo"] = None
    correo_activo["candado"] = None


def leer_correos():
    if not os.path.exists(ARCHIVO_CORREOS):
        return []
    with open(ARCHIVO_CORREOS, encoding="utf-8") as archivo:
        return [linea.strip() for linea in archivo if linea.strip()]


def guardar_correos(lista):
    with open(ARCHIVO_CORREOS, "w", encoding="utf-8") as archivo:
        for correo in lista:
            archivo.write(correo + "\n")


def registrar_correo(correo):
    lista = leer_correos()
    if correo not in lista:
        lista.append(correo)
        guardar_correos(lista)


def cerrar_sesion(mensaje=""):
    soltar_admin()
    soltar_correo()
    usuario["correo"] = None
    ventana_ingreso(mensaje)


def vigilar():
    if usuario["correo"] and usuario["correo"] not in leer_correos():
        cerrar_sesion("La administración quitó tu correo.\nVuelve a entrar con un código nuevo.")
    app.after(2000, vigilar)


def limpiar():
    for widget in app.winfo_children():
        widget.destroy()


def titulo(texto):
    tk.Label(app, text=texto, font=("Arial", 16, "bold")).pack(pady=10)


def ventana_ingreso(mensaje=""):
    limpiar()
    app.title("Ingreso - Join In")

    def enviar():
        correo = entrada.get().strip().lower()
        if not correo.endswith("@alumnos.ulagos.cl"):
            resultado.config(text="Usa tu correo @alumnos.ulagos.cl")
        elif tomar_correo(correo):
            ventana_codigo(correo)
        else:
            resultado.config(text="Ese correo ya está en uso en otra ventana.\nNo se puede ingresar.")

    tk.Label(app, text="+1", font=("Arial", 18, "bold"), bg="#FFD21F", width=3).pack(pady=8)
    titulo("Join In")
    tk.Label(app, text="¿Les falta uno pa' la pichanga?\n¿Buscas con quién estudiar?\n"
                       "Publícalo en Join In y deja que se vengan a sumar.\n"
                       "Solo estudiantes de la ULagos: tu U, tu lugar.").pack(pady=4)
    tk.Label(app, text="Correo institucional:").pack(pady=4)
    entrada = tk.Entry(app, width=32)
    entrada.pack(pady=4)
    boton = tk.Button(app, text="Enviarme el código", command=enviar)
    boton.pack(pady=8)
    resultado = tk.Label(app, text=mensaje, fg="red")
    resultado.pack(pady=4)


def ventana_codigo(correo):
    limpiar()
    app.title("Código - Join In")

    def entrar():
        codigo = entrada.get().strip()
        if codigo.isdigit() and len(codigo) == 6:
            ventana_nombre()
        else:
            resultado.config(text="El código tiene 6 números.")

    def cambiar_correo():
        soltar_correo()
        ventana_ingreso()

    titulo("Revisa tu correo")
    tk.Label(app, text=f"Mandamos un código a {correo}").pack(pady=4)
    entrada = tk.Entry(app, width=12, justify="center")
    entrada.pack(pady=8)
    tk.Button(app, text="Entrar", command=entrar).pack(pady=4)
    tk.Button(app, text="Cambiar el correo", command=cambiar_correo).pack(pady=4)
    resultado = tk.Label(app, text="", fg="red")
    resultado.pack(pady=4)


def ventana_nombre():
    limpiar()
    app.title("Tu nombre - Join In")

    def listo():
        nombre = entrada.get().strip()
        if nombre:
            usuario["nombre"] = nombre
            usuario["correo"] = correo_activo["correo"]
            registrar_correo(usuario["correo"])
            ventana_avisos()
        else:
            resultado.config(text="Escribe tu nombre.")

    titulo("¿Cómo te llamas?")
    tk.Label(app, text="Es el nombre que verán los demás.").pack(pady=4)
    entrada = tk.Entry(app, width=30)
    entrada.pack(pady=8)
    tk.Button(app, text="Listo, entrar", command=listo).pack(pady=4)
    resultado = tk.Label(app, text="", fg="red")
    resultado.pack(pady=4)


def ventana_avisos():
    limpiar()
    app.title("Avisos - Join In")

    def ver():
        seleccion = lista.curselection()
        if seleccion:
            ventana_detalle(AVISOS[seleccion[0]])
        else:
            resultado.config(text="Elige un aviso de la lista.")

    titulo(f"Hola, {usuario['nombre']}")
    tk.Label(app, text=f"Entraste como {correo_activo['correo']}", fg="gray").pack()
    tk.Label(app, text="Avisos abiertos:").pack(pady=4)
    lista = tk.Listbox(app, width=48, height=6)
    for aviso in AVISOS:
        lista.insert("end", f"{aviso[0]}  |  {aviso[1]}  |  faltan: {aviso[3]}")
    lista.pack(pady=4)
    tk.Button(app, text="Ver aviso", command=ver).pack(pady=4)
    tk.Button(app, text="+ Publicar un aviso", command=ventana_publicar).pack(pady=4)
    tk.Button(app, text="Mi buzón", command=ventana_buzon).pack(pady=4)
    tk.Button(app, text="Administración", command=ventana_clave).pack(pady=4)
    tk.Button(app, text="Cerrar sesión", command=cerrar_sesion).pack(pady=4)
    resultado = tk.Label(app, text="", fg="red")
    resultado.pack(pady=4)


def ventana_detalle(aviso):
    limpiar()
    app.title("Detalle del aviso - Join In")

    def sumarme():
        if aviso[0] not in buzon:
            buzon.append(aviso[0])
        resultado.config(text="¡Listo, te sumaste!")

    titulo(aviso[0])
    tk.Label(app, text=f"Cuándo: {aviso[1]}").pack(pady=2)
    tk.Label(app, text=f"Dónde: {aviso[2]}").pack(pady=2)
    tk.Label(app, text=f"Faltan: {aviso[3]}").pack(pady=2)
    tk.Button(app, text="Me sumo", command=sumarme).pack(pady=8)
    tk.Button(app, text="Volver a los avisos", command=ventana_avisos).pack(pady=4)
    resultado = tk.Label(app, text="", fg="green")
    resultado.pack(pady=4)


def ventana_publicar():
    limpiar()
    app.title("Publicar un aviso - Join In")

    def publicar():
        nombre = entrada_titulo.get().strip()
        lugar = entrada_lugar.get().strip()
        if nombre and lugar:
            AVISOS.append((nombre, "Mañana 18:00", lugar, int(faltan.get())))
            ventana_publicado(nombre)
        else:
            resultado.config(text="Escribe el título y el lugar.")

    titulo("Publicar un aviso")
    tk.Label(app, text="Categoría:").pack(pady=2)
    categoria = ttk.Combobox(app, values=["Fútbol", "Básquetbol", "Estudio", "Juegos de mesa", "Otro"],
                             state="readonly")
    categoria.current(0)
    categoria.pack(pady=2)
    tk.Label(app, text="Título:").pack(pady=2)
    entrada_titulo = tk.Entry(app, width=35)
    entrada_titulo.pack(pady=2)
    tk.Label(app, text="Lugar:").pack(pady=2)
    entrada_lugar = tk.Entry(app, width=35)
    entrada_lugar.pack(pady=2)
    tk.Label(app, text="¿Cuántos faltan?").pack(pady=2)
    faltan = tk.Spinbox(app, from_=1, to=20, width=5)
    faltan.pack(pady=2)
    tk.Button(app, text="Publicar aviso", command=publicar).pack(pady=8)
    tk.Button(app, text="Cancelar", command=ventana_avisos).pack(pady=2)
    resultado = tk.Label(app, text="", fg="red")
    resultado.pack(pady=4)


def ventana_publicado(nombre):
    limpiar()
    app.title("Aviso publicado - Join In")
    titulo("¡Listo, tu aviso está publicado!")
    tk.Label(app, text=f"«{nombre}» ya aparece en la lista.").pack(pady=4)
    tk.Button(app, text="Ver los avisos", command=ventana_avisos).pack(pady=8)
    tk.Button(app, text="Publicar otro", command=ventana_publicar).pack(pady=4)


def ventana_buzon():
    limpiar()
    app.title("Mi buzón - Join In")
    titulo("Mi buzón")
    tk.Label(app, text="Los avisos a los que te sumaste:").pack(pady=4)
    lista = tk.Listbox(app, width=40, height=6)
    for nombre in buzon:
        lista.insert("end", nombre)
    lista.pack(pady=4)
    if not buzon:
        tk.Label(app, text="Todavía no te sumas a nada.", fg="gray").pack(pady=4)
    tk.Button(app, text="Volver a los avisos", command=ventana_avisos).pack(pady=8)


def ventana_clave():
    limpiar()
    app.title("Administración - Join In")

    def entrar():
        if entrada.get() != "ulagos2026":
            resultado.config(text="Clave incorrecta.")
        elif admin["candado"] or tomar_admin():
            ventana_admin()
        else:
            resultado.config(text="Ya hay un administrador conectado.\nNo se puede ingresar.")

    titulo("Administración")
    tk.Label(app, text="Escribe la clave de administración:").pack(pady=4)
    entrada = tk.Entry(app, show="*", width=25)
    entrada.pack(pady=8)
    boton = tk.Button(app, text="Entrar", command=entrar)
    boton.pack(pady=4)
    tk.Button(app, text="Volver", command=ventana_avisos).pack(pady=4)
    resultado = tk.Label(app, text="", fg="red")
    resultado.pack(pady=4)
    if hay_otro_admin():
        resultado.config(text="Ya hay un administrador conectado.\nNo se puede ingresar.")
        entrada.config(state="disabled")
        boton.config(state="disabled")


def ventana_admin():
    limpiar()
    app.title("Panel de administración - Join In")

    def salir():
        soltar_admin()
        ventana_avisos()

    titulo("Panel de administración")
    tk.Button(app, text="Palabras del filtro", width=25, command=ventana_palabras).pack(pady=6)
    tk.Button(app, text="Correos registrados", width=25, command=ventana_correos).pack(pady=6)
    tk.Button(app, text="Salir de la administración", width=25, command=salir).pack(pady=12)


def ventana_palabras():
    limpiar()
    app.title("Palabras del filtro - Join In")

    def agregar():
        palabra = entrada.get().strip().lower()
        if palabra and palabra not in palabras:
            palabras.append(palabra)
            lista.insert("end", palabra)
            entrada.delete(0, "end")

    def quitar():
        seleccion = lista.curselection()
        if seleccion:
            palabras.remove(lista.get(seleccion[0]))
            lista.delete(seleccion[0])

    titulo("Palabras del filtro")
    tk.Label(app, text="Escribe una palabra para bloquear:").pack(pady=4)
    entrada = tk.Entry(app, width=25)
    entrada.pack(pady=4)
    tk.Button(app, text="Agregar a la lista", command=agregar).pack(pady=4)
    lista = tk.Listbox(app, width=30, height=6)
    for palabra in palabras:
        lista.insert("end", palabra)
    lista.pack(pady=4)
    tk.Button(app, text="Quitar la elegida", command=quitar).pack(pady=4)
    tk.Button(app, text="Volver al panel", command=ventana_admin).pack(pady=8)


def ventana_correos():
    limpiar()
    app.title("Correos registrados - Join In")

    def quitar():
        seleccion = lista.curselection()
        if seleccion:
            correo = lista.get(seleccion[0])
            guardar_correos([c for c in leer_correos() if c != correo])
            lista.delete(seleccion[0])
            resultado.config(text=f"Quitaste {correo}.")
        else:
            resultado.config(text="Elige un correo de la lista.")

    titulo("Correos registrados")
    tk.Label(app, text="Los correos que ya entraron a Join In:").pack(pady=4)
    lista = tk.Listbox(app, width=40, height=8)
    for correo in leer_correos():
        lista.insert("end", correo)
    lista.pack(pady=4)
    tk.Button(app, text="Quitar el correo elegido", command=quitar).pack(pady=4)
    tk.Button(app, text="Actualizar la lista", command=ventana_correos).pack(pady=4)
    tk.Button(app, text="Volver al panel", command=ventana_admin).pack(pady=4)
    resultado = tk.Label(app, text="", fg="green")
    resultado.pack(pady=4)


app = tk.Tk()
app.title("Join In")
app.geometry("460x480")
ventana_ingreso()
app.after(2000, vigilar)
app.mainloop()
