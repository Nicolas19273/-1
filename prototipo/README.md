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

`prototipo_simple.py` es la misma idea escrita como en clases: `tk.Label(app, ...)`,
`tk.Entry`, `tk.Button(..., command=...)` y una función por ventana. Cada función
borra lo que había con `limpiar()` y dibuja su ventana. Los colores de Join In se
ponen una sola vez al final con `app.option_add(...)`, así cada pieza sale verde,
amarilla o blanca sin repetirlo en cada línea.

Lo que funciona:

- Ingreso con correo `@alumnos.ulagos.cl` y un código de 6 números que aparece en
  un recuadro amarillo, como si llegara por correo.
- Avisos con filtro por categoría. «Me sumo» y «Salirme» cambian cuántos faltan; el
  dueño de un aviso puede eliminarlo.
- Publicar con categoría, día, hora, lugar y cuántos faltan.
- Mi buzón con «Me sumé» y «Organizo».
- Administración con clave `ulagos2026`: palabras del filtro (bloquean títulos,
  lugares y nombres) y correos registrados (quitar uno saca a esa persona).

Entre copias abiertas al mismo tiempo: solo hay un administrador (puerto 50777), un
correo no puede estar en dos copias (un puerto por correo) y las palabras del filtro y
los correos se comparten por dos archivos de texto junto al programa
(`palabras_filtro.txt` y `correos_registrados.txt`). Cada copia revisa cada 2 segundos
si su correo sigue registrado.

```bash
python prototipo/prototipo_simple.py
```
