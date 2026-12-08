# Prototipo de Join In (10 ventanas, sin conexión)

`prototipo_join_in.py` es un solo archivo en **Tkinter**, aparte del programa
real (`escritorio/`). Tiene las 10 ventanas de Join In con datos de ejemplo:
se puede hacer clic y pasar de una a otra, pero **no se conecta a nada ni
envía nada**. Los botones que harían algo de verdad (sumarse, comentar,
publicar) solo muestran un aviso abajo.

```bash
python prototipo/prototipo_join_in.py       # empieza en la ventana 1
python prototipo/prototipo_join_in.py 6     # empieza en la ventana 6
```

| # | Ventana | Se llega desde |
|---|---------|----------------|
| 1 | Ingreso con el correo de la U | Al abrir, o «Cerrar sesión» |
| 2 | Código que llega por correo | «Enviarme el código» |
| 3 | Nombre (la primera vez) | «Entrar» |
| 4 | Avisos (la principal) | «Listo, entrar», el logo o «Avisos» |
| 5 | Detalle de un aviso | Clic en cualquier aviso |
| 6 | Publicar un aviso | «Publicar un aviso» |
| 7 | Aviso publicado | «Publicar aviso» |
| 8 | Mi buzón | «Mi buzón» |
| 9 | Clave de administración | Menú del nombre → «Administración» |
| 10 | Panel de administración | «Entrar» (con cualquier clave) |

Abajo hay una barra con **Ventana anterior** y **Siguiente ventana** para
recorrerlas en orden. Solo usa lo que trae Python; si está la carpeta
`escritorio/` al lado, usa su letra de títulos (Literata), y si no, Georgia.

`prueba_prototipo.py` recorre las ventanas haciendo clic y revisa que cada
botón lleve a donde debe.
