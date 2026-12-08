# Join In

**Programa para computador** para que los estudiantes de la **Universidad de
Los Lagos** (Osorno) publiquen avisos del tipo «nos falta gente» (un partido,
un juego de mesa, un grupo de estudio, una salida) y otros se sumen con un
clic. Se entra una vez con el correo institucional `@alumnos.ulagos.cl`.

Hecho **completo en Python**: el programa con **Tkinter** (viene con Python) y
el servidor con Starlette.

**Descargar para Windows:** en
**https://github.com/Nicolas19273/-1/releases** baja **JoinIn.exe** de la
versión «Join In 2.0.N para computador» más nueva y ábrelo con doble clic. En
Mac o Linux se abre con Python: `python escritorio/main.py` (detalles en
`escritorio/README.md`).

Además hay un **prototipo** aparte, `prototipo/prototipo_join_in.py`: las 10
ventanas del programa, navegables, pero sin conexión (no envía nada).

Funciona **gratis** con estos servicios:

| Servicio | Para qué | Costo |
|----------|----------|-------|
| **GitHub** (github.com) | Guarda el código, prueba todo y arma JoinIn.exe | Gratis |
| **Render** (render.com) | Ejecuta el servidor al que se conecta el programa (`https://falta-uno.onrender.com`) | Gratis, sin tarjeta |
| **Neon** (neon.com) | Guarda los avisos (base de datos PostgreSQL) | Gratis, sin tarjeta y sin vencimiento |
| **Brevo** (brevo.com) | Envía el código de 6 dígitos para ingresar | Gratis hasta 300 correos al día |

> ¿Por qué Render y Neon? Render gratis borra sus archivos cada vez que el
> servidor se duerme, así que los avisos se guardan en Neon, que es permanente.

---

## Cómo está armado

```
Computador (programa Join In, Python + Tkinter)
   │  pedidos HTTPS con JSON, con el token del computador
   ▼
Render: app.py (API)  ──►  acceso.py, datos.py, filtro.py, lugares.py
                                │
                                ▼
                         Neon (PostgreSQL)
```

- El **programa** (`escritorio/`) dibuja las ventanas y le pide todo al
  servidor. La primera vez crea un **token al azar** y lo guarda en la carpeta
  de datos del usuario: así el servidor sabe que es el mismo computador.
- El **servidor** (`app.py`) responde en JSON en `/api/...`. Si alguien abre
  su dirección en el navegador, ve dónde bajar el programa.
- Cada vez que se sube un cambio a GitHub, **GitHub Actions** prueba el
  servidor, el programa y el prototipo, arma **JoinIn.exe** en Windows, lo
  abre para ver que arranca y lo publica en **Releases**
  (`.github/workflows/app.yml`). Render publica el servidor nuevo solo.
- La **app de Android** que hubo antes ya no se actualiza (su código quedó en
  la historia de GitHub). Sigue funcionando con el mismo servidor mientras
  alguien la tenga instalada.

---

## Publicar el servidor (≈15 minutos, mejor desde un computador)

### Paso 1 — Base de datos en Neon

1. Entra a **neon.com** y crea una cuenta (puedes entrar con Google o GitHub).
2. Crea un proyecto:
   - Nombre: `falta-uno`
   - Región: **AWS US East 1 (N. Virginia)** (la misma zona que Render, así es más rápida)
3. En el panel del proyecto, toca **Connect** y copia la *connection string*.
   Empieza con `postgresql://` y termina con algo como `sslmode=require`.
   Guárdala: funciona como una contraseña, no la publiques.

### Paso 2 — Publicar en Render

1. Entra a **render.com** y crea una cuenta **con tu GitHub**.
2. Toca **New** → **Blueprint** y elige este repositorio.
   Render lee `render.yaml` y ya sabe qué hacer (plan gratuito incluido).
3. Te pedirá **DATABASE_URL**: pega la connection string de Neon.
4. Toca **Deploy Blueprint** y espera unos 3 minutos.
5. El servidor queda en `https://falta-uno.onrender.com` (es la dirección que
   usa el programa, en `escritorio/joinin/cliente.py`).

<details>
<summary>Si no te aparece la opción Blueprint</summary>

**New** → **Web Service** → elige el repositorio y completa:

- Language / Runtime: **Python 3**
- Build Command: `pip install -r requirements.txt`
- Start Command: `python app.py`
- Instance Type: **Free**
- Environment Variables:
  - `DATABASE_URL` = la connection string de Neon
  - `PYTHON_VERSION` = `3.12.11`
</details>

### Paso 3 — El servidor duerme cuando nadie lo usa

Render gratis **duerme el servidor si pasan 15 minutos sin uso** y lo
**despierta solo** con el primer pedido. Por eso, la primera vez del día la
app muestra «Conectando con Join In…» hasta un minuto; después va normal. Los
avisos no se pierden: están en Neon. Mientras el programa está abierto, se
actualiza cada 20 segundos, así que el servidor no se duerme.

<details>
<summary>¿Y si quieres que no se duerma nunca?</summary>

En Render → servicio `falta-uno` → **Environment** → **Add Environment
Variable**: Key `DESPERTADOR`, Value `si` → **Save**. El servidor se visitará
solo cada 10 minutos (en **Logs** verás `[despertador] visita a /salud: 200`).
Para que tampoco se quede dormido tras un reinicio de Render, agrega además un
cronjob en cron-job.org a `https://falta-uno.onrender.com/salud` cada 10
minutos.

Ojo: Render regala 750 horas al mes por cuenta y un mes tiene hasta 744, así
que un servidor despierto todo el mes las ocupa casi todas.
</details>

`/salud` no consulta la base de datos, así que esas visitas no gastan las
horas gratis de Neon. El servidor además guarda los avisos en memoria y solo
vuelve a leer la base de datos cuando alguien publica o se une.

### Paso 4 — Envío de los códigos por correo (Brevo)

Para entrar, cada estudiante escribe su correo `@alumnos.ulagos.cl` y recibe
un código de 6 dígitos. Render gratis no deja enviar correos por SMTP, así que
el servidor usa la API de **Brevo**.

**Mientras no lo configures, todo funciona en modo de prueba:** el programa
muestra el código en pantalla, con el aviso «Modo de prueba», en vez de
enviarlo al correo. Sirve para mostrarla, pero así cualquiera podría entrar
con un correo ajeno: configúralo antes de abrirla a todos.

1. Crea una cuenta gratis en **brevo.com**.
2. **Remitente:** menú de tu cuenta → **Senders, Domains & Dedicated IPs** →
   **Senders** → **Add a sender**. Nombre: `Join In`; correo: uno tuyo.
   Brevo te manda un código a ese correo para verificarlo.
3. **Clave de la API:** menú de tu cuenta → **SMTP & API** → **API keys** →
   **Generate a new API key** → nombre `join-in` → copia la clave (empieza
   con `xkeysib-`; Brevo la muestra una sola vez). **No la publiques ni la
   mandes por chat:** funciona como una contraseña.
4. **IP de Render:** Brevo bloquea las llamadas desde direcciones IP que no
   conoce. En Render, abre el servicio → **Connect** (arriba a la derecha) →
   pestaña **Outbound** y copia las direcciones. En Brevo → menú de tu cuenta →
   **Security** → **Authorized IPs** → **Authorize IP address** y agrégalas
   (formato *IPv4 range* si vienen con `/`). Si prefieres no hacerlo, en esa
   misma pantalla puedes usar **Deactivate** en la fila **API keys**.
5. En Render → servicio `falta-uno` → **Environment** → **Add Environment
   Variable**, crea dos:
   - `BREVO_API_KEY` = la clave del punto 3
   - `CORREO_REMITENTE` = el correo que verificaste en el punto 2
6. **Save Changes**. Render reinicia el servidor y desde ahí los códigos
   llegan por correo (el aviso «Modo de prueba» desaparece del programa).

Si en **Logs** aparece `[acceso] Brevo respondió 401`, revisa la clave o el
punto 4; si dice `400`, el remitente no está verificado. Con un remitente
Gmail algunos códigos pueden llegar a **spam**; con un dominio propio llegan
mejor.

### Paso 5 — Activar la administración

1. En Render, entra al servicio `falta-uno` → **Environment** →
   **Add Environment Variable**.
2. Key: `CLAVE_ADMIN` · Value: una clave larga que no uses en otro lado
   (por ejemplo, 4 o 5 palabras al azar).
3. Toca **Save Changes**. Render reinicia el servidor solo (1 a 3 minutos).
4. La administración **no tiene botón a la vista**. Para entrar:
   - en la ventana de ingreso, haz **5 clics seguidos en el logo amarillo «+1»**;
   - o, ya dentro, **5 clics seguidos en el logo «+1 Join In»** de arriba.

   Escribe la clave y haz clic en **Entrar**. No hace falta haber ingresado con tu
   correo: si ya ingresaste, tu cuenta queda como administradora; si no, ese
   computador. Mientras administres, aparece **Administración** en el menú de tu
   cuenta (arriba a la derecha); a los demás estudiantes no les aparece.
   Queda así hasta que hagas clic en **Salir de la administración**.

Como la administración no exige ingresar con el correo, puedes entrar aunque
tu propio correo esté en uso en otro computador, y liberarlo desde **Correos en
uso**.

La clave nunca se guarda en el código ni en GitHub. Si alguien se equivoca
de clave 5 veces, queda bloqueado 15 minutos. Si cambias la clave, usa
**Cerrar todas las sesiones de administración** (en el Resumen).

Qué hay en la administración:

- **Resumen:** avisos abiertos, publicados, personas unidas, bloqueos,
  avisos eliminados y avisos con denuncias (últimos 7 días), más el total de
  avisos y de estudiantes registrados.
- **Denuncias:** los avisos que la gente denunció, con los motivos y
  comentarios. Puedes **sacarlo de la lista** o **descartar las denuncias**.
  Con 3 denuncias de personas distintas, el aviso se oculta de la lista
  hasta que lo revises.
- **Palabras del filtro:** agrega palabras o frases al filtro **al instante**.
  Cada una se filtra *siempre* o *solo en contexto inadecuado*: cuando
  aparece cerca (hasta 3 palabras) de alguna de sus palabras de contexto, y
  nunca dentro de sus excepciones. Ejemplo: «pico» con contexto «chupen, mi»
  y excepciones «y pico, pico de»: bloquea "mi pico" pero no "a las 5 y pico".
  Incluye un **probador** para ver si un texto se bloquearía.
- **Bloqueados:** lo que el filtro no dejó publicar (fecha, campo, texto y
  palabra detectada). Se guarda 30 días.
- **Todos los avisos:** con filtros (abiertos, completos, cerrados,
  cancelados):
  - **Sacar de la lista** (solo los abiertos): sale de la lista y quienes se habían
    unido lo ven en su buzón como "Cancelado por la administración".
  - **Borrar para siempre** (cualquiera): se quita de la base de datos con
    sus inscritos, comentarios y denuncias, sin dejar rastro.
  - **Borrar todos** deja la lista vacía; pide escribir
    BORRAR para confirmar. Los estudiantes y sus correos no se tocan.
- **Correos en uso:** la lista de correos con el nombre y el último uso.
  **Liberar** (pregunta antes) cierra su sesión y esa persona puede volver a
  entrar desde otro computador con un código nuevo. Su cuenta y sus avisos no
  se borran.

### Paso 6 — El programa para Windows

No hay que hacer nada: cada cambio que llega a `main` arma **JoinIn.exe** y lo
publica en Releases con la etiqueta `escritorio-v2.0.N`. El programa revisa
solo si hay una versión nueva y muestra **Hay una versión nueva de Join In**
→ **Actualizar**: baja el .exe nuevo, se cierra y se vuelve a abrir ya
actualizado, sin perder la sesión.

La primera vez, Windows puede decir **«Windows protegió su PC»** (el .exe no
está firmado por una empresa): **Más información** → **Ejecutar de todas
formas**.

### Hacer cambios después

Edita un archivo en GitHub (o súbelo de nuevo). Render publica el servidor
nuevo solo y GitHub Actions arma y publica un JoinIn.exe nuevo en unos 10
minutos. Los avisos no se pierden.

---

## Cómo funciona el programa

0. **Ingresar (una sola vez):** se escribe el correo `@alumnos.ulagos.cl`,
   llega un código de 6 dígitos (vale 10 minutos, 5 intentos) y, la primera
   vez, se escribe el nombre que verán los demás. El correo **nunca se
   muestra**. No hay contraseña. Después, ese computador entra directo.
   - **Un correo, un computador:** si alguien intenta entrar con un correo que
     ya está en uso en otro computador (o celular), el programa le avisa que
     **el correo ya está en uso** y no le envía el código.
   - **Para cambiar de computador,** se abre el menú del nombre (arriba a la
     derecha) → **Cerrar sesión**, y se entra desde el nuevo.
   - **Si se perdió el computador** (o se borraron sus datos), la
     administración **libera el correo** desde **Correos en uso**.
1. **Avisos:** la lista de avisos abiertos, con filtros por categoría. Cada
   fila muestra el día y la hora, el título, la categoría, el lugar, quién
   organiza, el costo y cuántos faltan (con un punto por persona). Se
   actualiza sola cada minuto, o con **Actualizar**.
2. **Publicar un aviso** (botón verde de arriba): categoría, título, detalles,
   día y hora, cuánto dura el aviso (**24 o 48 horas**), lugar, cuántos son y
   cuántos necesitan en total, y si tiene costo. Abajo se ve **cómo quedará
   en la lista** mientras se escribe.
   - **Lugar:** se escribe el nombre (ej. «Cancha del liceo»). Opcional:
     **Buscar en el mapa** busca canchas, plazas o calles de Osorno y guarda
     el punto exacto para «Cómo llegar».
   - **Costo:** «Gratis» o «Con costo». El monto acepta pesos (2000 o 2.000)
     y tiene un tope de **$80.000**.
3. **El aviso por dentro:** cuándo, dónde, costo, cuánto le queda abierto,
   detalles y **quiénes van** (quien organiza, los que vienen con esa persona,
   los que se sumaron por Join In y los lugares libres).
   - **Me sumo** anota con un clic; **Salirme** libera el lugar.
   - **Cómo llegar** abre Google Maps en el navegador.
   - **Copiar invitación** copia un texto listo para pegar en WhatsApp.
   - **Comentarios**, con el filtro de palabras. Cada uno borra los suyos; la
     administración, cualquiera.
   - **Denunciar este aviso**, eligiendo un motivo. Le llega a la
     administración.
   - Quien lo publicó puede **eliminarlo**: sale de la lista y a quienes se
     habían sumado les queda en el buzón como **cancelado**.
4. El aviso sale de la lista cuando se completa, cuando termina su plazo de
   24/48 h o cuando llega la hora del evento.
5. **Mi buzón:**
   - **Me sumé:** los eventos a los que te sumaste y cómo van. Se quitan solos
     3 horas después de que empieza cada evento.
   - **Organizo:** los que publicaste. Siguen ahí **aunque se llenen**, hasta
     que termina su plazo.
6. **Filtro de palabras inapropiadas** (`filtro.py` y `filtro_listas.py`): si
   el título, el lugar, los detalles, un comentario o el nombre tienen
   groserías, insultos u ofensas, el programa lo marca en rojo al salir del
   campo y el servidor no lo publica hasta corregirlo. Trae unas 590
   palabras, 86 frases y 255 reglas de contexto (por ejemplo, «pico» se
   bloquea en «chúpame el pico» pero no en «a las 5 y pico»).

**Límites contra abusos:** cada computador puede pedir códigos para 5 correos
por hora y cada red (IP) para 30, así nadie gasta los correos del día con
direcciones inventadas. Cada estudiante puede publicar 5 avisos cada 24 horas
y 30 comentarios por hora. La clave de administración se bloquea 15 minutos
con 5 intentos fallidos desde una IP o con 30 entre todas. La IP se toma de
`True-Client-IP` (la pone Cloudflare, delante de Render) y no de
`X-Forwarded-For`, que cualquiera puede inventar. Prueba:
`python pruebas/test_limites.py`.

Si dos personas hacen clic en «Me sumo» al mismo tiempo por el último cupo, solo una lo
consigue (la base de datos bloquea el aviso mientras anota a cada persona).
Tampoco se puede unir dos veces la misma persona, ni quien publicó el aviso.

---

## Probar en tu computador (opcional)

Con Python 3.12:

```bash
pip install -r requirements.txt
python pruebas/test_api.py                       # prueba el servidor
python escritorio/pruebas/test_escritorio.py     # prueba el programa abriendo sus ventanas
python prototipo/prueba_prototipo.py             # prueba el prototipo
```

Para usar el programa contra un servidor en tu computador, con datos de ejemplo:

```bash
python escritorio/pruebas/servidor_prueba.py 8765 una-clave          # servidor de prueba
python escritorio/pruebas/sembrar.py http://127.0.0.1:8765 una-clave # avisos de ejemplo
JOIN_IN_SERVIDOR=http://127.0.0.1:8765 python escritorio/main.py     # el programa
```

Sin `DATABASE_URL`, el servidor guarda los datos en un archivo local
`avisos.db`. Sin `BREVO_API_KEY`, el código para ingresar aparece en el
programa (modo de prueba).

## Archivos

| Archivo | Clase | Qué tiene |
|---------|-------|-----------|
| `app.py` | `API` | El servidor: recibe los pedidos del programa y responde en JSON. |
| `acceso.py` | `Acceso` | Ingreso con correo institucional: código, nombre y sesiones (un correo, un computador). |
| `datos.py` | `GestorAvisos`, `Administracion` | Las reglas (cupos, plazos, validaciones), la administración y la base de datos. |
| `filtro.py`, `filtro_listas.py` | `FiltroPalabras` | El filtro de palabras inapropiadas y sus listas. |
| `lugares.py` | `BuscadorLugares` | El buscador de lugares de Osorno (OpenStreetMap: Photon y Nominatim). |
| `escritorio/` | `AppJoinIn`, `ClienteAPI`, pantallas | El programa en Tkinter (ver `escritorio/README.md`). |
| `prototipo/` | `Prototipo`, `V01Ingreso` … `V10Admin` | Las 10 ventanas navegables, sin conexión. |
| `pruebas/` | | Pruebas del servidor (API, filtro y límites). |
| `requirements.txt` | | Las librerías que instala Render. |
| `render.yaml` | | Las instrucciones para que Render publique el servidor gratis. |
| `.github/workflows/app.yml` | | Prueba todo, arma JoinIn.exe y lo publica. |

Ajustes rápidos: zona horaria (`ZONA_HORARIA`) y categorías (`CATEGORIAS`) en
`datos.py`; colores por categoría en `escritorio/joinin/estilo.py`; ciudad del
buscador (`NOMBRE_ZONA`, `CENTRO`, `ZONA`) en `lugares.py`.

## Sobre el buscador de lugares

Usa servicios gratuitos de OpenStreetMap, sin claves: **Photon**
(photon.komoot.io) y, si falla, **Nominatim** (nominatim.openstreetmap.org).
Nominatim tiene una política de uso que hay que respetar
(https://operations.osmfoundation.org/policies/nominatim/): solo búsquedas
que la persona pide (no autocompletar), máximo 1 por segundo, identificarse y
dar crédito a OpenStreetMap. `lugares.py` lo cumple: consulta solo cuando la
persona toca «Buscar», espera 1 segundo entre consultas, recuerda lo ya
consultado, y el programa muestra «Datos de mapas © OpenStreetMap». Sirve para un
uso moderado; con muchísimos usuarios habría que usar un servicio propio o de
pago.

**Solo Osorno:** los servicios reciben el recuadro de Osorno y además se
descarta cualquier resultado que caiga fuera. Para cambiar de ciudad basta con
editar `CENTRO` y `ZONA` en `lugares.py`.
