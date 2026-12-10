# Prototipo de Join In (10 ventanas que funcionan sin conexión)

`prototipo_join_in.py` es un solo archivo en **Tkinter**, aparte del programa
real (`escritorio/`). Tiene las 10 ventanas de Join In y **todos los botones
hacen algo de verdad**, con los datos guardados en memoria mientras el
programa está abierto (no se conecta a internet; al cerrarlo, vuelve a los
datos de ejemplo).

```bash
python prototipo/prototipo_join_in.py       # empieza en la ventana 1
python prototipo/prototipo_join_in.py 6     # empieza en la ventana 6 (con Nicolás Pérez dentro)
```

| # | Ventana | Qué se puede hacer |
|---|---------|--------------------|
| 1 | Ingreso | Solo acepta correos `@alumnos.ulagos.cl`; avisa qué está mal |
| 2 | Código | El código de 6 números aparece en el recuadro del correo; 5 intentos, «Mandar otro código», «Cambiar el correo» |
| 3 | Tu nombre | Solo la primera vez (un correo que ya existe entra directo); pasa por el filtro de palabras |
| 4 | Avisos | Lista los avisos abiertos, filtra por categoría y abre cualquiera |
| 5 | Detalle del aviso | Me sumo, Salirme, Copiar invitación, Cómo llegar (abre el mapa), Denunciar, comentar y borrar comentarios; si es tuyo, Eliminar |
| 6 | Publicar un aviso | Formulario completo con validaciones, búsqueda de lugares de Osorno y vista previa en vivo |
| 7 | Aviso publicado | Ver el aviso, Copiar invitación, Publicar otro |
| 8 | Mi buzón | «Me sumé» y «Organizo», con el estado de cada aviso |
| 9 | Clave de administración | La clave es `ulagos2026` (5 intentos) |
| 10 | Panel de administración | Resumen con cifras reales, Denuncias (descartar o sacar), **Palabras del filtro** (agregar a la lista, quitar y probar), Bloqueados, Todos los avisos (filtrar, sacar, borrar, borrar todos) y Correos en uso (liberar) |

Las palabras que se agregan en «Palabras del filtro» aparecen en la lista
«Palabras agregadas» y desde ese momento bloquean títulos, lugares,
detalles, comentarios y nombres. Cada palabra puede tener «solo si aparece
cerca de» y «menos en», por ejemplo *pico* cerca de *chupa*, menos en
*hora pico*. Lo que el filtro frena queda en «Bloqueados».

Solo usa lo que trae Python. Si está la carpeta `escritorio/` al lado, usa su
letra de títulos (Literata); si no, Georgia.

`prueba_prototipo.py` usa el prototipo como una persona: entra con un correo
nuevo, se suma, comenta, denuncia, publica, agrega palabras al filtro y
revisa que bloqueen, y prueba cada sección de la administración.

## Versión simple

`prototipo_simple.py` es la misma idea en 396 líneas, escrita como en clases:
`tk.Label(app, ...).pack()`, `tk.Entry`, `tk.Button(..., command=...)` y una
función por ventana (`ventana_ingreso`, `ventana_codigo`, ... `ventana_admin`).
Cada función borra lo que había con `limpiar()` y dibuja su ventana. Las 10
ventanas se recorren con sus botones; algunas revisan lo escrito (correo de la
U, código de 6 números, clave) y otras guardan cosas en listas (sumarse,
publicar, palabras del filtro).

Solo puede haber un administrador a la vez, aunque abras el programa dos veces:
al entrar con la clave, el programa toma el puerto 50777 del computador
(`tomar_admin`). Si otra copia ya lo tiene, la ventana de la clave dice «Ya hay
un administrador conectado» y no deja entrar. El puerto se suelta al salir de
la administración o al cerrar el programa.

El panel de administración tiene dos partes: «Palabras del filtro» y «Correos
registrados». Cada correo que entra queda anotado en `correos_registrados.txt`,
al lado del programa, así que todas las copias ven la misma lista. Desde
«Correos registrados» el administrador elige un correo y lo quita. Cada copia
revisa ese archivo cada 2 segundos (`vigilar`): si su correo ya no está, cierra
la sesión y vuelve al ingreso con el aviso «La administración quitó tu correo».

Con los correos pasa lo mismo: cada correo usa su propio puerto, entre el 51000
y el 60999 (`puerto_de`). Si una copia ya entró con un correo, otra copia que
intente entrar con ese mismo correo ve «Ese correo ya está en uso en otra
ventana». El correo se suelta con «Cambiar el correo», «Cerrar sesión» o al
cerrar el programa.

```bash
python prototipo/prototipo_simple.py
```
