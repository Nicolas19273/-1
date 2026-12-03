"""
Prueba los límites contra abusos (sin servidor, directo con las clases):

  * códigos de ingreso: tope por celular y por IP (nadie gasta los correos del día),
  * clave de administración: tope por IP y entre todas las IP juntas,
  * avisos y comentarios: tope por estudiante,
  * la IP real sale de True-Client-IP (Cloudflare) y no de X-Forwarded-For.

    python pruebas/test_limites.py
"""

from __future__ import annotations

import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import datos  # noqa: E402

if not datos.usa_postgres():
    datos.RUTA_BD = Path(tempfile.mkdtemp()) / "limites.db"
datos.inicializar()

import acceso  # noqa: E402
import filtro  # noqa: E402
from datos import ErrorValidacion  # noqa: E402


def falla(funcion, *args, contiene: str = "", **kw) -> str:
    try:
        funcion(*args, **kw)
    except ErrorValidacion as error:
        assert contiene in str(error), (contiene, str(error))
        return str(error)
    raise AssertionError(f"{funcion.__name__} debía fallar")


# 1) Códigos: tope por celular (5 correos distintos por hora)
a = acceso.Acceso()
a.SEGUNDOS_ENTRE_ENVIOS = 0
cel = "1" * 32
for i in range(a.MAX_ENVIOS_POR_CELULAR):
    a.enviar_codigo(f"alumno{i}@alumnos.ulagos.cl", cel, "200.1.1.1")
falla(a.enviar_codigo, "otro@alumnos.ulagos.cl", cel, "200.1.1.1", contiene="este celular")
a.enviar_codigo("otro@alumnos.ulagos.cl", "2" * 32, "200.1.1.1")  # otro celular en la misma red sí puede
print("OK: códigos con tope por celular")

# 2) Códigos: tope por IP, aunque cada pedido venga con un celular «nuevo»
b = acceso.Acceso()
b.SEGUNDOS_ENTRE_ENVIOS = 0
for i in range(b.MAX_ENVIOS_POR_IP):
    b.enviar_codigo(f"red{i}@alumnos.ulagos.cl", f"{i:032x}", "200.2.2.2")
falla(b.enviar_codigo, "uno.mas@alumnos.ulagos.cl", "f" * 32, "200.2.2.2", contiene="esta red")
b.enviar_codigo("uno.mas@alumnos.ulagos.cl", "f" * 32, "200.3.3.3")  # desde otra red sí
print("OK: códigos con tope por IP")

# 3) Si el envío falla, el intento no cuenta para el tope
def envio_roto(correo, codigo):
    raise ErrorValidacion("No pudimos enviar el correo.")

c = acceso.Acceso(enviar=envio_roto)
c.SEGUNDOS_ENTRE_ENVIOS = 0
for i in range(c.MAX_ENVIOS_POR_CELULAR + 2):
    falla(c.enviar_codigo, f"roto{i}@alumnos.ulagos.cl", "3" * 32, "200.4.4.4", contiene="No pudimos enviar")
print("OK: un envío fallido no gasta el tope")

# 4) Clave de administración: 5 por IP, y 30 entre todas las IP
adm = datos.Administracion(datos.gestor, filtro.filtro_palabras, clave="clave-correcta-larga")
for _ in range(adm.MAX_INTENTOS):
    falla(adm.entrar, "celular:x", "mala", "10.0.0.1", contiene="Clave incorrecta")
falla(adm.entrar, "celular:x", "clave-correcta-larga", "10.0.0.1", contiene="Demasiados intentos")
ip = 2
while ip * adm.MAX_INTENTOS <= adm.MAX_INTENTOS_TOTAL:  # cambiando de IP en cada tanda…
    for _ in range(adm.MAX_INTENTOS):
        falla(adm.entrar, "celular:x", "mala", f"10.0.0.{ip}", contiene="Clave incorrecta")
    ip += 1
# …igual se llega al tope total: ni la clave correcta entra desde una IP nueva por 15 minutos
falla(adm.entrar, "celular:y", "clave-correcta-larga", "10.9.9.9", contiene="Demasiados intentos")
otra = datos.Administracion(datos.gestor, filtro.filtro_palabras, clave="clave-correcta-larga")
otra.entrar("celular:z", "clave-correcta-larga", "10.9.9.9")  # sin intentos fallidos entra normal
assert otra.es_admin("celular:z")
otra.quitar_todos_los_admin()
print("OK: clave de admin con tope por IP y total")

# 5) Avisos: máximo por estudiante cada 24 horas
ahora = datetime.now(datos.ZONA_HORARIA).replace(second=0, microsecond=0)
base = {
    "titulo": "Pichanga en la ULagos",
    "categoria": "futbol",
    "lugar": "Cancha de pasto sintético",
    "inicio_evento": ahora + timedelta(hours=5),
    "personas_actuales": 8,
    "personas_necesarias": 10,
    "duracion_horas": 24,
    "valor": 0,
}
g = datos.gestor
for i in range(g.MAX_AVISOS_POR_DIA):
    g.crear_aviso(base, "persona-spam", ahora=ahora)
falla(g.crear_aviso, base, "persona-spam", ahora=ahora, contiene="últimas 24 horas")
g.crear_aviso(base, "otra-persona", ahora=ahora)  # a los demás no les afecta
manana = ahora + timedelta(hours=25)  # al día siguiente puede de nuevo
g.crear_aviso({**base, "inicio_evento": manana + timedelta(hours=5)}, "persona-spam", ahora=manana)
print("OK: tope de avisos por estudiante cada 24 horas")

# 6) Comentarios: máximo por hora (además de los 10 segundos entre uno y otro)
aviso = g.crear_aviso(base, "organiza", ahora=ahora)
with datos._conexion() as con:  # quien comenta tiene que estar registrado
    con.ejecutar(
        "INSERT INTO estudiantes (persona_id, correo, nombre, creado_en) VALUES (?, ?, ?, ?)",
        ("conversa", "conversa@alumnos.ulagos.cl", "Conversa", datos._a_ts(ahora)),
    )
for i in range(datos.MAX_COMENTARIOS_POR_HORA):
    g.comentar(aviso.id, "conversa", f"pregunta {i}", ahora=ahora + timedelta(seconds=11 * i))
falla(
    g.comentar, aviso.id, "conversa", "una más",
    ahora=ahora + timedelta(seconds=11 * datos.MAX_COMENTARIOS_POR_HORA), contiene="última hora",
)
g.comentar(aviso.id, "conversa", "ya pasó la hora", ahora=ahora + timedelta(hours=2))
print("OK: tope de comentarios por hora")

# 7) La IP: True-Client-IP (Cloudflare) y nunca el primer valor de X-Forwarded-For
import app  # noqa: E402
from starlette.requests import Request  # noqa: E402


def pedido(encabezados: dict[str, str], cliente: str = "1.1.1.1") -> Request:
    return Request({
        "type": "http",
        "headers": [(k.lower().encode(), v.encode()) for k, v in encabezados.items()],
        "client": (cliente, 1234),
    })


app.EN_INTERNET = True
assert app.API._ip(pedido({"True-Client-IP": "190.5.5.5", "X-Forwarded-For": "6.6.6.6, 190.5.5.5"})) == "190.5.5.5"
assert app.API._ip(pedido({"CF-Connecting-IP": "190.7.7.7"})) == "190.7.7.7"
assert app.API._ip(pedido({}, cliente="190.8.8.8")) == "190.8.8.8"
app.EN_INTERNET = False  # en el computador se usa la conexión directa
assert app.API._ip(pedido({"True-Client-IP": "6.6.6.6"}, cliente="127.0.0.1")) == "127.0.0.1"
print("OK: IP real desde Cloudflare, sin creerle a X-Forwarded-For")

print("OK: límites contra abusos")
