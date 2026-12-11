# Proyecto CV — Lucas Beronne

Genera tu CV en PDF con texto real (vectorial, seleccionable, apto para ATS).
Toda la lógica vive en un solo lugar: `generar_cv.py`. Hay dos formas de
usarla — línea de comandos o una interfaz web — pero ambas llaman a las
mismas funciones, así que el diseño y el contenido son siempre consistentes.

## Opción 1 — Interfaz web (recomendada)

**Requisitos** (una sola vez):
```bash
pip install -r requirements.txt
```

**Uso:**
```bash
python app.py
```
Abrí **http://localhost:5000** en tu navegador.

- **Teléfono**: queda linkeado a WhatsApp (`wa.me`, sin mensaje predefinido).
- **LinkedIn y Otros** (encabezado) aceptan una URL pegada tal cual
  (`https://...`) o un link estilo Markdown `[texto](url)` si querés que se
  vea un texto distinto a la URL — en los dos casos queda como hipervínculo
  real y funcional en el PDF.
- **Sección Web**: es una lista (como Cursos) — agregá, quitá o reordená
  tantos sitios como quieras (portfolio, GitHub, blog, etc.), cada uno con
  su etiqueta y URL, con separación visual entre cada uno.
- **Sobre mí** respeta los saltos de línea/párrafo que escribas.
- Editá los campos de la izquierda (siempre en español — es la fuente de
  datos) y la vista previa de la derecha (que renderiza `generar_cv.py` en
  el servidor) se actualiza sola. El panel de edición está organizado en
  pestañas — **Perfil, Habilidades, Experiencia, Educación, Cursos, Diseño**
  — para no tener que scrollear por todo el formulario.
- Una sección sin contenido (Web, Sobre mí, Habilidades, Experiencia,
  Educación o Cursos) no se muestra en el CV — ni el título ni el hueco
  vacío. Para que desaparezca del todo alcanza con dejarla vacía (por
  ejemplo, borrar todas las habilidades, o la URL y la etiqueta de Web).
- **Plantilla**: 5 diseños para elegir (mismo contenido y estructura, cambia
  color/fuente/estilo) — **Clásico** es el principal/default, y además
  **Moderno** (sidebar con panel de color), **Minimalista** (sin cajas, todo
  en texto plano), **Compacto** (más denso, para entrar en menos hojas) y
  **Elegante** (tipografía serif).
- **Columnas**: *Dos columnas* (default) o *Una columna* (todo apilado a todo
  el ancho — ojo, suele ocupar más de 1 hoja porque el contenido ya no corre
  en paralelo). Con dos columnas, **Panel angosto** elige si el panel de
  Web/Habilidades/Educación/Cursos va a la izquierda (default) o a la derecha.
- **Colores y tipografía** (independiente de la plantilla elegida): **Color de
  acento** con selector de color (si no elegís nada, usa el de la plantilla —
  "Restablecer" vuelve a eso; en Moderno, el panel de sidebar se retinta
  automáticamente para hacer juego con el color elegido), **Fuente** (la de
  la plantilla, o Arial/Verdana/Georgia/Courier New) y **Tamaño de letra**
  (Pequeño/Normal/Grande).
- Si el contenido no entra en una hoja A4, la vista previa muestra tantas
  hojas como haga falta, cada una con su margen real (arriba/abajo), en vez
  de recortar con scroll. Para eso genera el PDF real de fondo y te manda esa
  imagen — tarda un toque más que la vista de 1 página, que sigue siendo
  instantánea.
- Agregá, eliminá o reordená (↑ ↓) ítems de Habilidades, Experiencia,
  Educación y Cursos.
- **Orden de Habilidades**: *Automático* empaqueta los tags para llenar cada
  fila lo más posible (mide el ancho real de cada texto, no es un simple
  orden alfabético/por longitud); *Manual* respeta el orden en que los
  dejaste con ↑ ↓.
- Subí o quitá tu foto con los botones junto a la miniatura, y elegí su
  **tamaño** (Pequeña/Normal/Grande).
- **Vista ES / Vista EN** cambia el idioma de la vista previa (requiere
  internet). No traduce nombres propios, empresas ni habilidades técnicas.
  Ver [Traducción al inglés](#traducción-al-inglés) para los proveedores.
- **Guardar** descarga un archivo de configuración (`Nombre-CV-config.json`)
  con todo tu CV. **No toca el servidor**: `data.json` nunca se pisa. Guardá
  ese archivo donde quieras (es tu backup) y editá tranquilo.
- **Importar** vuelve a cargar una configuración `.json` que hayas guardado
  antes — reemplaza lo que estés editando por lo del archivo.
- **Exportar PDF** descarga el CV en el idioma que estés viendo (ES o EN,
  según el toggle de arriba) — un solo botón para los dos. Tampoco toca
  `data.json`: solo genera el PDF.
- `data.json` es el estado inicial que carga la web al abrir (tu info de
  arranque). La app nunca lo sobrescribe; para cambiarlo a mano, editalo vos
  o importá/guardá vía los archivos de config.

Para exportar necesitás además WeasyPrint **o** tener Chrome/Edge instalado
(si no hay WeasyPrint, se usa el navegador como motor de PDF automáticamente).
`requirements.txt` ya incluye `pymupdf`, que limpia el header de impresión
que Chrome estampa (fecha/URL/página) cuando se usa ese fallback.

## Opción 2 — Línea de comandos

**Uso:**
```bash
python generar_cv.py            # genera CV-generado.pdf
python generar_cv.py --en        # + CV-generado-en.pdf (traducido)
python generar_cv.py --selfcheck # corre el chequeo interno de orden de skills
```

Si existe `data.json` (creado por la interfaz web), el script lo usa. Si no,
edita el diccionario `DATA` al principio de `generar_cv.py` con tu información.
La foto sale de `assets/foto.jpg` (o del path que pongas en `DATA["foto"]`).
La plantilla es `DATA["plantilla"]` (`clasico` por default; opciones en
`generar_cv.TEMPLATES`).

**Requisitos opcionales:**
```bash
pip install weasyprint          # mejor calidad de PDF (si no, usa Chrome/Edge)
pip install pymupdf             # limpia el header de impresión del fallback Chrome/Edge
```

`--en` no necesita nada extra (la traducción usa solo la stdlib de Python).

## Traducción al inglés

Cada texto se traduce con el primer proveedor que responda, en este orden:

1. **DeepL** — solo si definís `DEEPL_API_KEY` (plan Free: 500.000
   caracteres/mes, se saca en deepl.com/pro-api). Es la opción más estable y
   la de mejor calidad.
2. **Google Translate** (endpoint público, sin key). Google a veces bloquea la
   IP por un rato (error 429 / captcha). Cuando pasa, se lo deja de usar
   10 minutos y se sigue con el próximo.
3. **MyMemory** (sin key): 5.000 caracteres/día, o 50.000 si definís
   `MYMEMORY_EMAIL` con tu mail. Un CV completo son ~2.000 caracteres.

Las traducciones se guardan en `.translate_cache.json` (no se versiona): un
texto ya traducido no se vuelve a pedir nunca, ni al reiniciar el servidor;
solo se traduce lo que editaste. Si una traducción no te gusta, editala a
mano en ese archivo (o borrá la entrada para que se vuelva a pedir).

Si algún texto no se pudo traducir, la web avisa cuántos quedaron en español;
si no se pudo traducir ninguno (sin internet), muestra el error en vez de un
CV a medio traducir.

## Publicar la web

`data.json`, `assets/foto.*` y los `CV-generado*.pdf` están en `.gitignore`
(no se suben al repo) porque tienen tus datos personales y tu foto -- si el
repo va a ser público, mejor así. El `DATA` seed de `generar_cv.py` (lo que
se usa si no hay `data.json`) quedó con los campos de contacto vacíos por lo
mismo. En el primer uso (local o ya desplegado) completá tus datos desde la
interfaz web y **Guardar** -- ahí se crea `data.json` con tu información real
en el servidor donde corra la app.

Para desplegarla en un hosting que corra Python (Render, Railway, Fly.io,
PythonAnywhere, etc.):
- Ya incluye `Procfile` (`web: gunicorn app:app`) y `gunicorn` está en
  `requirements.txt` -- la mayoría de esos hostings lo detectan solo.
- `app.py` lee el puerto de la variable de entorno `PORT` (la mayoría de los
  hostings la define sola) y el modo debug de `FLASK_DEBUG` (dejarla sin
  definir = debug apagado, correcto para producción).
- **No hay login.** Cualquiera con la URL puede editar y guardar tus datos
  (`/api/save`) o generar PDFs. Si vas a publicar la URL, definí las
  variables de entorno `CV_USER` y `CV_PASS` en el hosting para activar un
  login HTTP Basic que protege todo el sitio; si no las definís, queda sin
  auth (igual que en local).
- El disco de algunos hostings gratuitos es efímero (se borra en cada
  redeploy) -- si es tu caso, `data.json` y la foto subida no van a
  persistir entre deploys; conviene chequear ese detalle del plan que
  elijas.

### Con Docker (para tu propio servidor)

La forma más simple de instalarlo en un servidor propio. En Linux el PDF lo
genera **WeasyPrint** (incluido en la imagen, con sus libs de sistema y la
fuente Liberation Sans) -- no hace falta Chrome/Edge como en Windows, y el
resultado es visualmente idéntico.

```bash
docker compose up -d --build      # buildea y levanta en http://localhost:5000
docker compose logs -f            # ver logs
docker compose down               # parar
```

- **Tus datos persisten**: `docker-compose.yml` monta `./data.json` y
  `./assets/` desde el host, así que lo que editás y **Guardás** queda en esos
  archivos y sobrevive a un rebuild o restart del contenedor.
- **Login opcional**: descomentá `CV_USER`/`CV_PASS` en `docker-compose.yml`
  si el servidor va a quedar accesible desde internet (si no, queda sin auth).
- **Sin compose**, a mano:
  ```bash
  docker build -t proyecto-cv .
  docker run -d -p 5000:5000 \
    -v "$PWD/data.json:/app/data.json" -v "$PWD/assets:/app/assets" \
    proyecto-cv
  ```
- Detrás de un dominio con HTTPS: poné un reverse proxy (nginx/Caddy/Traefik)
  delante del puerto 5000.

## Contenido de la carpeta

```
proyecto-cv/
├── generar_cv.py        Toda la lógica: datos, plantilla, orden de skills,
│                         traducción y generación de PDF
├── app.py                Interfaz web (Flask) sobre generar_cv.py
├── templates/editor.html  Página del editor
├── static/favicon.svg     Ícono de la pestaña del navegador
├── requirements.txt       Dependencias (pip install -r requirements.txt)
├── Procfile               Comando de arranque para el hosting (gunicorn)
├── Dockerfile             Imagen Docker (incluye WeasyPrint para el PDF en Linux)
├── docker-compose.yml     Levanta el contenedor con tus datos persistidos
├── data.json              Tus datos editados desde la web (se crea solo, no va al repo)
├── CV-generado.pdf        Último PDF generado (no va al repo)
├── assets/
│   └── foto.jpg            Tu foto (no va al repo)
└── README.md                Este archivo
```

`cv-editor.html` (versión anterior, standalone, sin backend) quedó
deprecado: duplicaba el contenido y el diseño a mano, no traducía, y su PDF
era una imagen no seleccionable. Se conserva en la carpeta por si lo necesitás,
pero no se mantiene más.
