import os
import random
import socket
import tkinter as tk
import zlib
from tkinter import messagebox, ttk

FONDO = "#F4F6F2"
BLANCO = "#FFFFFF"
TINTA = "#1E2420"
GRIS = "#5B645E"
VERDE = "#17603E"
VERDE_OSCURO = "#0F4A2F"
AMARILLO = "#FFD21F"
ROJO = "#A8321F"

CATEGORIAS = ["Fútbol", "Básquetbol", "Vóleibol", "Estudio", "Juegos de mesa", "Salida", "Otro"]
AVISOS = [
    {"titulo": "Pichanga 7 vs 7", "categoria": "Fútbol", "cuando": "Hoy 20:30", "lugar": "Cancha Campus Chuyaca",
     "faltan": 1, "organiza": "Camila Rojas", "correo": "camila.rojas@alumnos.ulagos.cl", "inscritos": []},
    {"titulo": "Catan y Dixit", "categoria": "Juegos de mesa", "cuando": "Mañana 18:00", "lugar": "Sala de estudiantes",
     "faltan": 3, "organiza": "Fernanda Vera", "correo": "fernanda.vera@alumnos.ulagos.cl", "inscritos": []},
    {"titulo": "Estudio de Cálculo II", "categoria": "Estudio", "cuando": "Mañana 16:00", "lugar": "Biblioteca Chuyaca",
     "faltan": 2, "organiza": "Matías Soto", "correo": "matias.soto@alumnos.ulagos.cl", "inscritos": []},
    {"titulo": "3 vs 3 de básquetbol", "categoria": "Básquetbol", "cuando": "Mañana 19:00", "lugar": "Gimnasio ULagos",
     "faltan": 2, "organiza": "Diego Muñoz", "correo": "diego.munoz@alumnos.ulagos.cl", "inscritos": []},
]
usuario = {"nombre": "Estudiante", "correo": None}
admin = {"candado": None}
PUERTO_ADMIN = 50777
correo_activo = {"correo": None, "candado": None}
codigo_enviado = {"valor": ""}
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CORREOS = os.path.join(CARPETA, "correos_registrados.txt")
ARCHIVO_PALABRAS = os.path.join(CARPETA, "palabras_filtro.txt")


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


def leer_lista(archivo):
    if not os.path.exists(archivo):
        return []
    with open(archivo, encoding="utf-8") as f:
        return [linea.strip() for linea in f if linea.strip()]


def guardar_lista(archivo, lista):
    with open(archivo, "w", encoding="utf-8") as f:
        for elemento in lista:
            f.write(elemento + "\n")


def registrar_correo(correo):
    correos = leer_lista(ARCHIVO_CORREOS)
    if correo not in correos:
        correos.append(correo)
        guardar_lista(ARCHIVO_CORREOS, correos)


def palabra_prohibida(texto):
    palabras_texto = [p.strip(".,;:!?¡¿\"'()") for p in texto.lower().split()]
    for palabra in leer_lista(ARCHIVO_PALABRAS):
        if palabra in palabras_texto:
            return palabra
    return None


def es_mio(aviso):
    return aviso["correo"] == usuario["correo"]


def me_uni(aviso):
    return any(i["correo"] == usuario["correo"] for i in aviso["inscritos"])


def estado(aviso):
    if aviso["faltan"] == 0:
        return "Completo"
    return f"Faltan {aviso['faltan']}"


def cerrar_sesion(mensaje=""):
    soltar_admin()
    soltar_correo()
    usuario["correo"] = None
    ventana_ingreso(mensaje)


def vigilar():
    if usuario["correo"] and usuario["correo"] not in leer_lista(ARCHIVO_CORREOS):
        cerrar_sesion("La administración quitó tu correo.\nVuelve a entrar con un código nuevo.")
    app.after(2000, vigilar)


def limpiar():
    for widget in app.winfo_children():
        widget.destroy()


def titulo(texto):
    tk.Label(app, text=texto, font=("Segoe UI", 16, "bold")).pack(pady=10)


def encabezado():
    barra = tk.Frame(app, bg=VERDE)
    barra.pack(fill="x")
    tk.Label(barra, text="+1", bg=AMARILLO, font=("Segoe UI", 11, "bold"), width=3).pack(side="left", padx=10, pady=8)
    tk.Label(barra, text="Join In", bg=VERDE, fg=BLANCO, font=("Segoe UI", 13, "bold")).pack(side="left")
    tk.Label(barra, text=usuario["nombre"], bg=VERDE, fg=BLANCO).pack(side="right", padx=12)


def ventana_ingreso(mensaje=""):
    limpiar()
    app.title("Ingreso - Join In")

    def enviar():
        correo = entrada.get().strip().lower()
        if not correo.endswith("@alumnos.ulagos.cl") or correo.count("@") != 1 or " " in correo:
            resultado.config(text="Usa tu correo @alumnos.ulagos.cl")
        elif tomar_correo(correo):
            codigo_enviado["valor"] = str(random.randint(100000, 999999))
            ventana_codigo(correo)
        else:
            resultado.config(text="Ese correo ya está en uso en otra ventana.\nNo se puede ingresar.")

    tk.Label(app, text="+1", font=("Segoe UI", 20, "bold"), bg=AMARILLO, width=3).pack(pady=(30, 8))
    titulo("Join In")
    tk.Label(app, text="¿Les falta uno pa' la pichanga?\n¿Buscas con quién estudiar?\n"
                       "Publícalo en Join In y deja que se vengan a sumar.\n"
                       "Solo estudiantes de la ULagos: tu U, tu lugar.", fg=GRIS).pack(pady=4)
    tk.Label(app, text="Correo institucional:").pack(pady=(14, 4))
    entrada = tk.Entry(app, width=34)
    entrada.pack(pady=4, ipady=3)
    boton = tk.Button(app, text="Enviarme el código", command=enviar)
    boton.pack(pady=10)
    resultado = tk.Label(app, text=mensaje, fg=ROJO)
    resultado.pack(pady=4)


def ventana_codigo(correo):
    limpiar()
    app.title("Código - Join In")

    def entrar():
        if entrada.get().strip() == codigo_enviado["valor"]:
            ventana_nombre()
        else:
            resultado.config(text="El código no es correcto.")

    def otro_codigo():
        codigo_enviado["valor"] = str(random.randint(100000, 999999))
        ventana_codigo(correo)

    def cambiar_correo():
        soltar_correo()
        ventana_ingreso()

    titulo("Revisa tu correo")
    tk.Label(app, text=f"Mandamos un código a {correo}", fg=GRIS).pack(pady=4)
    tk.Label(app, text=f"Correo de Join In: tu código es {codigo_enviado['valor']}", bg=AMARILLO,
             padx=12, pady=6).pack(pady=10)
    entrada = tk.Entry(app, width=12, justify="center", font=("Segoe UI", 14))
    entrada.pack(pady=8)
    tk.Button(app, text="Entrar", command=entrar).pack(pady=4)
    tk.Button(app, text="Mandar otro código", command=otro_codigo, bg=BLANCO, fg=VERDE).pack(pady=4)
    tk.Button(app, text="Cambiar el correo", command=cambiar_correo, bg=BLANCO, fg=VERDE).pack(pady=4)
    resultado = tk.Label(app, text="", fg=ROJO)
    resultado.pack(pady=4)


def ventana_nombre():
    limpiar()
    app.title("Tu nombre - Join In")

    def listo():
        nombre = entrada.get().strip()
        if not nombre:
            resultado.config(text="Escribe tu nombre.")
        elif not nombre.replace(" ", "").isalpha():
            resultado.config(text="Usa solo letras.")
        elif palabra_prohibida(nombre):
            resultado.config(text="Ese nombre tiene una palabra no permitida.")
        else:
            usuario["nombre"] = nombre
            usuario["correo"] = correo_activo["correo"]
            registrar_correo(usuario["correo"])
            ventana_avisos()

    titulo("¿Cómo te llamas?")
    tk.Label(app, text="Es el nombre que verán los demás.", fg=GRIS).pack(pady=4)
    entrada = tk.Entry(app, width=30)
    entrada.pack(pady=8, ipady=3)
    tk.Button(app, text="Listo, entrar", command=listo).pack(pady=4)
    resultado = tk.Label(app, text="", fg=ROJO)
    resultado.pack(pady=4)


def ventana_avisos():
    limpiar()
    encabezado()
    app.title("Avisos - Join In")
    visibles = []

    def llenar(evento=None):
        lista.delete(0, "end")
        visibles.clear()
        for aviso in AVISOS:
            if filtro.get() in ("Todas", aviso["categoria"]):
                visibles.append(aviso)
                lista.insert("end", f"{aviso['titulo']}  |  {aviso['cuando']}  |  {estado(aviso)}")

    def ver():
        seleccion = lista.curselection()
        if seleccion:
            ventana_detalle(visibles[seleccion[0]])
        else:
            resultado.config(text="Elige un aviso de la lista.")

    titulo(f"Hola, {usuario['nombre']}")
    tk.Label(app, text=f"Entraste como {correo_activo['correo']}", fg=GRIS).pack()
    fila = tk.Frame(app)
    fila.pack(pady=8)
    tk.Label(fila, text="Categoría:").pack(side="left", padx=4)
    filtro = ttk.Combobox(fila, values=["Todas"] + CATEGORIAS, state="readonly", width=16)
    filtro.current(0)
    filtro.bind("<<ComboboxSelected>>", llenar)
    filtro.pack(side="left")
    lista = tk.Listbox(app, width=52, height=7)
    lista.pack(pady=4)
    llenar()
    tk.Button(app, text="Ver aviso", command=ver).pack(pady=3)
    tk.Button(app, text="+ Publicar un aviso", command=ventana_publicar, bg=AMARILLO, fg=TINTA).pack(pady=3)
    tk.Button(app, text="Mi buzón", command=ventana_buzon).pack(pady=3)
    tk.Button(app, text="Administración", command=ventana_clave, bg=BLANCO, fg=VERDE).pack(pady=3)
    tk.Button(app, text="Cerrar sesión", command=cerrar_sesion, bg=BLANCO, fg=ROJO).pack(pady=3)
    resultado = tk.Label(app, text="", fg=ROJO)
    resultado.pack(pady=4)


def ventana_detalle(aviso):
    limpiar()
    encabezado()
    app.title("Detalle del aviso - Join In")

    def sumarme():
        aviso["inscritos"].append({"nombre": usuario["nombre"], "correo": usuario["correo"]})
        aviso["faltan"] -= 1
        ventana_detalle(aviso)

    def salirme():
        aviso["inscritos"] = [i for i in aviso["inscritos"] if i["correo"] != usuario["correo"]]
        aviso["faltan"] += 1
        ventana_detalle(aviso)

    def eliminar():
        if messagebox.askyesno("Eliminar aviso", "¿Seguro que quieres eliminar tu aviso?"):
            AVISOS.remove(aviso)
            ventana_avisos()

    titulo(aviso["titulo"])
    tk.Label(app, text=aviso["categoria"], bg=AMARILLO, padx=8).pack()
    tk.Label(app, text=f"Cuándo: {aviso['cuando']}").pack(pady=(10, 2))
    tk.Label(app, text=f"Dónde: {aviso['lugar']}").pack(pady=2)
    tk.Label(app, text=f"Organiza: {aviso['organiza']}").pack(pady=2)
    tk.Label(app, text=estado(aviso), fg=VERDE, font=("Segoe UI", 12, "bold")).pack(pady=6)
    nombres = ", ".join(i["nombre"] for i in aviso["inscritos"]) or "nadie todavía"
    tk.Label(app, text=f"Se sumaron: {nombres}", fg=GRIS, wraplength=420).pack(pady=2)
    if es_mio(aviso):
        tk.Label(app, text="Este aviso es tuyo", fg=VERDE).pack(pady=4)
        tk.Button(app, text="Eliminar aviso", command=eliminar, bg=ROJO).pack(pady=6)
    elif me_uni(aviso):
        tk.Label(app, text="Ya estás dentro", fg=VERDE).pack(pady=4)
        tk.Button(app, text="Salirme", command=salirme, bg=BLANCO, fg=ROJO).pack(pady=6)
    elif aviso["faltan"] > 0:
        tk.Button(app, text="Me sumo", command=sumarme, bg=AMARILLO, fg=TINTA).pack(pady=8)
    tk.Button(app, text="Volver a los avisos", command=ventana_avisos, bg=BLANCO, fg=VERDE).pack(pady=4)


def ventana_publicar():
    limpiar()
    encabezado()
    app.title("Publicar un aviso - Join In")

    def publicar():
        nombre = entrada_titulo.get().strip()
        lugar = entrada_lugar.get().strip()
        prohibida = palabra_prohibida(nombre + " " + lugar)
        if not nombre or not lugar:
            resultado.config(text="Escribe el título y el lugar.")
        elif prohibida:
            resultado.config(text=f"No se puede publicar: «{prohibida}» no está permitida.")
        else:
            AVISOS.append({"titulo": nombre, "categoria": categoria.get(), "cuando": f"{dia.get()} {hora.get()}",
                           "lugar": lugar, "faltan": int(faltan.get()), "organiza": usuario["nombre"],
                           "correo": usuario["correo"], "inscritos": []})
            ventana_publicado(nombre)

    titulo("Publicar un aviso")
    tk.Label(app, text="Categoría:").pack(pady=2)
    categoria = ttk.Combobox(app, values=CATEGORIAS, state="readonly")
    categoria.current(0)
    categoria.pack(pady=2)
    tk.Label(app, text="Título:").pack(pady=2)
    entrada_titulo = tk.Entry(app, width=36)
    entrada_titulo.pack(pady=2, ipady=2)
    tk.Label(app, text="Cuándo:").pack(pady=2)
    fila = tk.Frame(app)
    fila.pack(pady=2)
    dia = ttk.Combobox(fila, values=["Hoy", "Mañana", "Pasado mañana"], state="readonly", width=14)
    dia.current(1)
    dia.pack(side="left", padx=4)
    hora = ttk.Combobox(fila, values=[f"{h:02d}:00" for h in range(8, 23)], state="readonly", width=7)
    hora.current(10)
    hora.pack(side="left", padx=4)
    tk.Label(app, text="Lugar:").pack(pady=2)
    entrada_lugar = tk.Entry(app, width=36)
    entrada_lugar.pack(pady=2, ipady=2)
    tk.Label(app, text="¿Cuántos faltan?").pack(pady=2)
    faltan = tk.Spinbox(app, from_=1, to=20, width=5, state="readonly")
    faltan.pack(pady=2)
    tk.Button(app, text="Publicar aviso", command=publicar).pack(pady=(10, 4))
    tk.Button(app, text="Cancelar", command=ventana_avisos, bg=BLANCO, fg=VERDE).pack(pady=2)
    resultado = tk.Label(app, text="", fg=ROJO)
    resultado.pack(pady=4)


def ventana_publicado(nombre):
    limpiar()
    encabezado()
    app.title("Aviso publicado - Join In")
    titulo("¡Listo, tu aviso está publicado!")
    tk.Label(app, text=f"«{nombre}» ya aparece en la lista.", fg=GRIS).pack(pady=4)
    tk.Button(app, text="Ver los avisos", command=ventana_avisos).pack(pady=8)
    tk.Button(app, text="Publicar otro", command=ventana_publicar, bg=BLANCO, fg=VERDE).pack(pady=4)


def ventana_buzon():
    limpiar()
    encabezado()
    app.title("Mi buzón - Join In")
    titulo("Mi buzón")
    for texto, avisos in (("Me sumé:", [a for a in AVISOS if me_uni(a)]),
                          ("Organizo:", [a for a in AVISOS if es_mio(a)])):
        tk.Label(app, text=texto, font=("Segoe UI", 11, "bold")).pack(pady=(8, 2))
        if avisos:
            lista = tk.Listbox(app, width=52, height=4)
            for aviso in avisos:
                lista.insert("end", f"{aviso['titulo']}  |  {aviso['cuando']}  |  {estado(aviso)}")
            lista.pack(pady=2)
        else:
            tk.Label(app, text="Nada por ahora.", fg=GRIS).pack(pady=2)
    tk.Button(app, text="Volver a los avisos", command=ventana_avisos, bg=BLANCO, fg=VERDE).pack(pady=12)


def ventana_clave():
    limpiar()
    encabezado()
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
    entrada.pack(pady=8, ipady=3)
    boton = tk.Button(app, text="Entrar", command=entrar)
    boton.pack(pady=4)
    tk.Button(app, text="Volver", command=ventana_avisos, bg=BLANCO, fg=VERDE).pack(pady=4)
    resultado = tk.Label(app, text="", fg=ROJO)
    resultado.pack(pady=4)
    if hay_otro_admin():
        resultado.config(text="Ya hay un administrador conectado.\nNo se puede ingresar.")
        entrada.config(state="disabled")
        boton.config(state="disabled")


def ventana_admin():
    limpiar()
    encabezado()
    app.title("Panel de administración - Join In")

    def salir():
        soltar_admin()
        ventana_avisos()

    titulo("Panel de administración")
    tk.Label(app, text=f"Avisos: {len(AVISOS)}     Correos registrados: {len(leer_lista(ARCHIVO_CORREOS))}     "
                       f"Palabras bloqueadas: {len(leer_lista(ARCHIVO_PALABRAS))}", fg=GRIS).pack(pady=(0, 10))
    tk.Button(app, text="Palabras del filtro", width=25, command=ventana_palabras).pack(pady=6)
    tk.Button(app, text="Correos registrados", width=25, command=ventana_correos).pack(pady=6)
    tk.Button(app, text="Salir de la administración", width=25, command=salir, bg=BLANCO, fg=ROJO).pack(pady=12)


def ventana_palabras():
    limpiar()
    encabezado()
    app.title("Palabras del filtro - Join In")

    def agregar():
        palabra = entrada.get().strip().lower()
        palabras = leer_lista(ARCHIVO_PALABRAS)
        if palabra and palabra not in palabras:
            palabras.append(palabra)
            guardar_lista(ARCHIVO_PALABRAS, palabras)
            lista.insert("end", palabra)
            entrada.delete(0, "end")

    def quitar():
        seleccion = lista.curselection()
        if seleccion:
            palabra = lista.get(seleccion[0])
            guardar_lista(ARCHIVO_PALABRAS, [p for p in leer_lista(ARCHIVO_PALABRAS) if p != palabra])
            lista.delete(seleccion[0])

    titulo("Palabras del filtro")
    tk.Label(app, text="Bloquean títulos, lugares y nombres. Escribe una palabra:", fg=GRIS).pack(pady=4)
    entrada = tk.Entry(app, width=25)
    entrada.pack(pady=4, ipady=3)
    tk.Button(app, text="Agregar a la lista", command=agregar).pack(pady=4)
    lista = tk.Listbox(app, width=30, height=6)
    for palabra in leer_lista(ARCHIVO_PALABRAS):
        lista.insert("end", palabra)
    lista.pack(pady=4)
    tk.Button(app, text="Quitar la elegida", command=quitar, bg=ROJO).pack(pady=4)
    tk.Button(app, text="Volver al panel", command=ventana_admin, bg=BLANCO, fg=VERDE).pack(pady=8)


def ventana_correos():
    limpiar()
    encabezado()
    app.title("Correos registrados - Join In")

    def quitar():
        seleccion = lista.curselection()
        if seleccion:
            correo = lista.get(seleccion[0])
            guardar_lista(ARCHIVO_CORREOS, [c for c in leer_lista(ARCHIVO_CORREOS) if c != correo])
            lista.delete(seleccion[0])
            resultado.config(text=f"Quitaste {correo}.")
        else:
            resultado.config(text="Elige un correo de la lista.")

    titulo("Correos registrados")
    tk.Label(app, text="Los correos que ya entraron a Join In:", fg=GRIS).pack(pady=4)
    lista = tk.Listbox(app, width=40, height=8)
    for correo in leer_lista(ARCHIVO_CORREOS):
        lista.insert("end", correo)
    lista.pack(pady=4)
    tk.Button(app, text="Quitar el correo elegido", command=quitar, bg=ROJO).pack(pady=4)
    tk.Button(app, text="Actualizar la lista", command=ventana_correos).pack(pady=4)
    tk.Button(app, text="Volver al panel", command=ventana_admin, bg=BLANCO, fg=VERDE).pack(pady=4)
    resultado = tk.Label(app, text="", fg=VERDE)
    resultado.pack(pady=4)


app = tk.Tk()
app.title("Join In")
app.geometry("520x640")
app.configure(bg=FONDO)
app.option_add("*Font", "{Segoe UI} 10")
app.option_add("*Background", FONDO)
app.option_add("*Foreground", TINTA)
app.option_add("*Button.Background", VERDE)
app.option_add("*Button.Foreground", BLANCO)
app.option_add("*Button.activeBackground", VERDE_OSCURO)
app.option_add("*Button.activeForeground", BLANCO)
app.option_add("*Button.relief", "flat")
app.option_add("*Button.padX", 14)
app.option_add("*Button.padY", 5)
app.option_add("*Button.cursor", "hand2")
app.option_add("*Entry.Background", BLANCO)
app.option_add("*Entry.relief", "solid")
app.option_add("*Listbox.Background", BLANCO)
app.option_add("*Listbox.relief", "solid")
app.option_add("*Listbox.selectBackground", VERDE)
app.option_add("*Spinbox.readonlyBackground", BLANCO)
ttk.Style().theme_use("clam")
ventana_ingreso()
app.after(2000, vigilar)
app.mainloop()
