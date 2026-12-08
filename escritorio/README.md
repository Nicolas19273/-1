# Join In para computador

El programa de Join In hecho con **Tkinter** (la biblioteca de ventanas que
viene con Python). Se conecta al mismo servidor de siempre
(`https://falta-uno.onrender.com`), así que todos ven los mismos avisos.

## Abrirlo

- **Windows:** baja **JoinIn.exe** de
  https://github.com/Nicolas19273/-1/releases (la versión «Join In 2.0.N para
  computador» más nueva) y ábrelo con doble clic. No se instala nada. La
  primera vez Windows puede decir «Windows protegió su PC»: **Más
  información** → **Ejecutar de todas formas**.
- **Con Python (Windows, Mac o Linux):** desde la carpeta del repositorio,

  ```bash
  pip install -r escritorio/requirements.txt   # opcional: hora de Chile en Windows
  python escritorio/main.py
  ```

  En Linux, si dice que falta `tkinter`: `sudo apt install python3-tk`.

## Actualizaciones

Al abrir, el programa pregunta a GitHub si hay una versión nueva. Si la hay,
aparece una franja amarilla: **Hay una versión nueva de Join In** →
**Actualizar**. En el .exe, baja la versión nueva, se cierra y se abre solo ya
actualizado (la sesión no se pierde). Si se abrió con Python, abre la página
de versiones. También está en el menú del nombre → **Buscar actualizaciones**.

## Dónde guarda la sesión

En un archivo `sesion.json` dentro de la carpeta de datos del usuario
(`%APPDATA%\JoinIn` en Windows, `~/Library/Application Support/JoinIn` en Mac,
`~/.config/joinin` en Linux). Tiene solo el token que identifica al
computador. Si se borra, hay que entrar de nuevo con un código (y, como el
correo quedó unido al token anterior, liberarlo desde la administración).

## Cómo está hecho

```
escritorio/
  main.py                   abre el programa
  joinin/
    app.py                  AppJoinIn: la ventana, la barra de arriba, el cambio entre
                            pantallas, los pedidos al servidor y las actualizaciones
    cliente.py              ClienteAPI: habla con el servidor (urllib + JSON)
    tareas.py               los pedidos corren en otro hilo: la ventana no se congela
    sesion.py               dónde se guarda el token del computador
    formato.py              textos de fechas, cupos y precios
    estilo.py               colores, letras y el zoom de la pantalla
    componentes.py          botones redondeados, campos, la fila de un aviso, los puntitos
    actualizar.py           bajar e instalar el .exe nuevo
    pantallas/              inicio, ingreso, tablero, aviso, crear, buzón, admin
    assets/                 ícono y la letra Literata de los títulos (licencia OFL)
  herramientas/armar_letras.py   cómo se armó la letra a partir de Literata
  pruebas/
    test_escritorio.py      abre las ventanas de verdad y hace clic como una persona
    servidor_prueba.py      un servidor de Join In local, sin correos, para probar
    sembrar.py              avisos y personas de ejemplo
    capturas.py             fotos de cada ventana con datos de ejemplo
```

**Diseño:** una página sencilla. Fondo blanco, títulos en Literata (una letra
con serifas, de lectura), el resto en la letra del sistema (Segoe UI en
Windows), verde para lo que se puede tocar y el amarillo del «+1» para lo que
falta: «Faltan 2» va marcado como con destacador y cada persona es un punto
(verde si ya va, amarillo si falta).

**La administración** no tiene botón a la vista: cinco clics seguidos en el
logo «+1» (en el ingreso o arriba a la izquierda) y la clave del servidor.

**El .exe** lo arma GitHub Actions en Windows con PyInstaller
(`.github/workflows/app.yml`), lo abre para revisar que llega al ingreso y lo
publica en Releases cuando el cambio llega a `main`.
