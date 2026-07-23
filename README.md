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

- Editá los campos de la izquierda (siempre en español — es la fuente de
  datos) y la vista previa de la derecha (que renderiza `generar_cv.py` en
  el servidor) se actualiza sola.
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
- Subí o quitá tu foto con los botones junto a la miniatura.
- **Vista ES / Vista EN** cambia el idioma de la vista previa (con
  `deep-translator`, requiere internet). No traduce nombres propios,
  empresas ni habilidades técnicas.
- **Guardar** graba tus cambios en `data.json` (no toca `generar_cv.py`).
- **Exportar PDF** descarga el CV en el idioma que estés viendo (ES o EN,
  según el toggle de arriba) — un solo botón para los dos.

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

**Requisitos opcionales:**
```bash
pip install weasyprint          # mejor calidad de PDF (si no, usa Chrome/Edge)
pip install pymupdf             # limpia el header de impresión del fallback Chrome/Edge
pip install deep-translator     # para --en
```

## Contenido de la carpeta

```
proyecto-cv/
├── generar_cv.py        Toda la lógica: datos, plantilla, orden de skills,
│                         traducción y generación de PDF
├── app.py                Interfaz web (Flask) sobre generar_cv.py
├── templates/editor.html  Página del editor
├── requirements.txt       Dependencias (pip install -r requirements.txt)
├── data.json              Tus datos editados desde la web (se crea solo)
├── CV-generado.pdf        Último PDF generado
├── assets/
│   └── foto.jpg            Tu foto
└── README.md                Este archivo
```

`cv-editor.html` (versión anterior, standalone, sin backend) quedó
deprecado: duplicaba el contenido y el diseño a mano, no traducía, y su PDF
era una imagen no seleccionable. Se conserva en la carpeta por si lo necesitás,
pero no se mantiene más.
