#!/usr/bin/env python3
"""
Generador de CV — replica el formato/diseño del CV original de Lucas Beronne.

CÓMO USAR:
1. Editá la sección "DATOS DEL CV" más abajo con tu información actualizada
   (podés pegar ahí los bullets con métricas del documento CV-Lucas-Beronne-revisado.md).
2. Corré:  python3 generar_cv.py
3. El PDF se genera en la misma carpeta como "CV-generado.pdf".

Requisitos: pip install weasyprint --break-system-packages
"""

from html import escape
import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

# ============================================================
# DATOS DEL CV — editá acá tu información (o usá la interfaz web,
# que guarda los cambios en data.json sin tocar este archivo)
# ============================================================

DATA = {
    "nombre": "LUCAS ARIEL BERONNE",
    "rol": "Desarrollador SR",
    "foto": "assets/foto.jpg",  # ruta a tu foto (dejar "" para no mostrar foto)
    "contacto": {
        "telefono": "+54 9 11 3333-3435",
        "email": "lucasberonne@gmail.com",
        "linkedin": "https://www.linkedin.com/in/lucas-beronne/",
        "web": "https://github.com/luckberonne",
        "ubicacion": "CABA, Argentina",
    },
    "sobre_mi": (
        "Desarrollador fullstack con más de 5 años de experiencia construyendo "
        "y optimizando soluciones para banca y entornos B2B. Me especializo en "
        "resolver problemas complejos, mejorar el rendimiento de las aplicaciones "
        "y escribir código mantenible, incorporando nuevas tecnologías de forma "
        "continua."
    ),
    "portfolio_label": "Portfolio",
    "portfolio_url": "https://www.lucasberonne.com.ar/",

    "habilidades_orden": "auto",  # "auto" (empaqueta para llenar filas) o "manual" (respeta el orden de la lista)
    "habilidades": [
        "Github Actions", "Skills", "MCPs",
        ".NET Core/Framework", "WPF", "Git",
        "SQL", "CSS", "Java", "Miro",
        "Html", "Vite", "Azure",
        "Agile", "Figma", "MySQL",
        "SCRUM", "Kafka", "Devops",
        "Blazor", "Github", "Python",
        "Kibana", "Angular", "Next js",
        "Node js", "Jenkins", "Copilot",
        "Grafana", "Agentes", "Tailwind",
        "Api Rest", "Typescript",
        "Javascript", "SQL Server",
        "PostgreSQL", "Sonar Qube",
    ],

    "experiencia": [
        {
            "titulo": "Desarrollador SR - Comex",
            "empresa": "Banco Galicia",
            "fecha": "11/2024 - Presente",
            "lugar": "CABA, Argentina",
            "bullets": [
                "Optimicé los tiempos de respuesta de backend y frontend en aplicaciones de comercio exterior.",
                "Mejoré la calidad del código y reduje deuda técnica con Kibana y SonarQube.",
                "Propuse y apliqué mejoras de arquitectura en proyectos backend y frontend.",
                "Automaticé los despliegues mediante Jenkins.",
                "Implementé funcionalidades de inteligencia artificial en procesos del banco.",
                "Desarrollé validaciones de negocio para la operatoria bancaria.",
                "Diseñé e integré microservicios.",
            ],
        },
        {
            "titulo": "Desarrollador SSR - Portal Proveedores",
            "empresa": "Planexware S.A.",
            "fecha": "06/2022 - 11/2024",
            "lugar": "CABA, Argentina",
            "bullets": [
                "Definí la arquitectura y desarrollé APIs REST.",
                "Elaboré documentación técnica.",
                "Desarrollé procesos y funcionalidades en .NET y Angular 10+.",
                "Resolví tickets de soporte a través del CRM.",
                "Capacité a desarrolladores junior.",
                "Investigué e implementé nuevas tecnologías.",
            ],
        },
        {
            "titulo": "Desarrollador JR - Innovación y tecnología",
            "empresa": "Planexware S.A.",
            "fecha": "05/2021 - 06/2022",
            "lugar": "CABA, Argentina",
            "bullets": [
                "Desarrollé APIs REST y aplicaciones web con Angular.",
                "Migré soluciones legacy a nuevas plataformas.",
                "Creé y modifiqué stored procedures en SQL Server.",
                "Cargué y mantuve datos en tablas de SQL Server.",
                "Automaticé tareas manuales recurrentes.",
            ],
        },
        {
            "titulo": "Tester QA (Pasantía) - Running Assurance",
            "empresa": "Planexware S.A.",
            "fecha": "11/2019 - 05/2021",
            "lugar": "CABA, Argentina",
            "bullets": [
                "Diseñé planes de prueba.",
                "Ejecuté pruebas unitarias, de regresión, estrés e integración.",
                "Registré y di seguimiento a los resultados en Azure.",
            ],
        },
    ],

    "educacion": [
        {
            "titulo": "Analista de Sistemas",
            "institucion": "ORT",
            "fecha": "01/2025 - Presente",
            "lugar": "CABA, Argentina",
        },
        {
            "titulo": "Ingeniería de Sistemas",
            "institucion": "UTN - FRBA",
            "fecha": "01/2018 - 2024",
            "lugar": "CABA, Argentina",
        },
    ],

    "cursos": [
        {"titulo": "INGLÉS - INTERMEDIATE", "institucion": "AACI Asociación de Cultura Inglesa B2"},
        {"titulo": "DevOps, integración y agilidad continua", "institucion": "U.T.N. - Centro e-learning"},
        {"titulo": "Ciberseguridad", "institucion": "I.T.B.A. - Instituto Tecnológico"},
    ],
}

# ============================================================
# PLANTILLA / DISEÑO — no hace falta tocar esto para actualizar contenido
# ============================================================

CSS = """
@page {
    size: A4;
    margin: 18mm 15mm;
}
* { box-sizing: border-box; }
body {
    font-family: 'Liberation Sans', Arial, sans-serif;
    color: #1f2328;
    font-size: 9.6pt;
    line-height: 1.31;
}
/* @page margin (arriba) solo lo respetan los motores de impresión/PDF -- un
navegador normal la ignora en pantalla. Este padding replica ese margen SOLO
para la vista previa en pantalla (editor web); al exportar corre bajo media
print/PDF, donde este bloque no aplica y @page sigue siendo la única fuente
de margen (evita duplicarlo página tras página en un CV de 2+ hojas). */
@media screen {
    body { padding: 18mm 15mm; box-sizing: border-box; }
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 1px solid #d9dce1;
    padding-bottom: 7px;
    margin-bottom: 9px;
}
.header-left h1 {
    font-size: 21.8pt;
    font-weight: 800;
    letter-spacing: 0.3px;
    margin: 0 0 2px 0;
    color: #16181d;
}
.header-left .rol {
    color: #2f6fed;
    font-size: 11.5pt;
    font-weight: 600;
    margin: 0 0 7px 0;
}
.contact-row {
    font-size: 8.75pt;
    color: #45494f;
    line-height: 1.6;
}
.contact-row span { white-space: nowrap; }
.contact-row .sep { color: #c7cbd1; white-space: normal; }
.photo {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
    margin-left: 16px;
}
.columns {
    display: flex;
    gap: 20px;
}
.col-left {
    width: 35%;
    border-right: 1px solid #e3e5e9;
    padding-right: 14px;
}
.col-right {
    width: 65%;
}
.section-title {
    font-size: 8.75pt;
    font-weight: 700;
    letter-spacing: 0.7px;
    color: #8a8f98;
    text-transform: uppercase;
    border-bottom: 1px solid #d9dce1;
    padding-bottom: 4px;
    margin: 0 0 7px 0;
}
.section { margin-bottom: 13px; }
.sobre-mi { font-size: 9.3pt; color: #33373d; text-align: justify; }
.web-item { display: flex; align-items: center; gap: 6px; font-size: 9pt; }
.web-item .label { font-weight: 600; }
.web-item a { color: #2f6fed; text-decoration: none; word-break: break-all; }
.skills { display: flex; flex-wrap: wrap; gap: 5px; }
.skill-tag {
    border: 1px solid #d9dce1;
    border-radius: 5px;
    padding: 3px 7px;
    font-size: 8.35pt;
    color: #33373d;
    white-space: nowrap;
}
.exp-entry, .edu-entry { margin-bottom: 10px; page-break-inside: avoid; }
.exp-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: nowrap;
    gap: 8px;
}
.exp-title { font-weight: 700; font-size: 10pt; color: #16181d; flex: 1 1 auto; min-width: 0; }
.exp-meta { font-size: 8.2pt; color: #6b7076; white-space: nowrap; flex: 0 0 auto; }
.exp-empresa { color: #2f6fed; font-weight: 600; font-size: 9.35pt; margin: 1px 0 4px 0; }
ul.bullets { margin: 4px 0 0 0; padding-left: 14px; }
ul.bullets li { margin-bottom: 2px; font-size: 9pt; color: #33373d; }
.cursos-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 7px 16px;
}
.curso-item { width: 46%; margin-bottom: 6px; }
.curso-titulo { color: #2f6fed; font-weight: 600; font-size: 9pt; }
.curso-inst { color: #6b7076; font-size: 8.2pt; }

/* La columna izquierda es angosta (30%): apilar en 1 sola columna en vez de 2 */
.col-left .exp-head { flex-direction: column; align-items: flex-start; gap: 1px; }
.col-left .exp-meta { margin-top: 1px; }
.col-left .cursos-grid { flex-direction: column; gap: 6px; }
.col-left .curso-item { width: 100%; }
"""


def load_data():
    """DATA es el valor semilla; data.json (si existe) manda -- lo escribe la web."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return json.loads(json.dumps(DATA))  # copia: nadie debe mutar la constante semilla


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# Títulos de sección por idioma (el resto del contenido vive en DATA).
LABELS = {
    "es": {"web": "Web", "habilidades": "Habilidades", "educacion": "Educación",
           "cursos": "Cursos", "sobre_mi": "Sobre mí", "experiencia": "Experiencia"},
    "en": {"web": "Web", "habilidades": "Skills", "educacion": "Education",
           "cursos": "Courses", "sobre_mi": "About me", "experiencia": "Experience"},
}


# Ancho real (en px a 96dpi) del contenedor .skills dentro de .col-left, medido
# renderizando la página: A4 210mm - 15mm*2 de margen = 180mm de contenido;
# col-left 35% de eso, menos su padding-right (14px) y la parte del gap de
# .columns que le toca. ponytail: si cambiás anchos de columna o de página,
# volvé a medir (build_html + un screenshot/dump-dom con .skills.clientWidth).
_SKILLS_ROW_WIDTH_PX = 216
_SKILL_TAG_PAD_PX = 16  # padding horizontal (7px*2) + borde (1px*2)
_SKILLS_GAP_PX = 5


def _tag_width_px(text):
    try:
        import fitz  # PyMuPDF: métrica real de Helvetica (compatible con Arial/Liberation Sans)
        text_w_pt = fitz.get_text_length(text, fontname="helv", fontsize=8.35)
        return text_w_pt * 96 / 72 + _SKILL_TAG_PAD_PX
    except ImportError:
        return len(text) * 5.2 + _SKILL_TAG_PAD_PX  # aproximación burda sin pymupdf


def order_skills(skills, mode="auto"):
    """"manual": respeta el orden guardado (el de los botones ↑↓ del editor).
    "auto": empaquetado real por fila (best-fit decreasing) para maximizar el
    aprovechamiento lateral -- no es solo ordenar, es armar cada fila con la
    combinación de tags que más la llena antes de pasar a la siguiente."""
    if mode == "manual" or not skills:
        return list(skills)

    remaining = [(s, _tag_width_px(s)) for s in skills]
    rows = []
    while remaining:
        remaining.sort(key=lambda item: -item[1])
        row, space, i = [], _SKILLS_ROW_WIDTH_PX, 0
        while i < len(remaining):
            name, w = remaining[i]
            needed = w if not row else w + _SKILLS_GAP_PX
            if needed <= space:
                row.append(remaining.pop(i))
                space -= needed
            else:
                i += 1
        rows.append(row)
    return [name for row in rows for name, _ in row]


_translate_cache = {}  # persiste mientras viva el proceso -- evita re-traducir en cada toggle ES/EN


def translate_data(data):
    """Traduce DATA es->en con deep-translator (requiere internet, sin API key).
    Deja intactos: nombre, empresas/instituciones, skills (términos técnicos),
    URLs, email y teléfono. ponytail: dep opcional, sólo se importa acá.
    Las ~20 llamadas de red van en paralelo (concurrent.futures, stdlib) porque
    en serie tardaban 20+ segundos -- demasiado para un toggle de vista previa."""
    from concurrent.futures import ThreadPoolExecutor
    from deep_translator import GoogleTranslator
    import copy

    d = copy.deepcopy(data)

    texts = set()

    def collect(text):
        if text and text.strip():
            texts.add(text)

    collect(d["rol"])
    collect(d["sobre_mi"])
    collect(d["contacto"].get("ubicacion", ""))
    for e in d["experiencia"]:
        collect(e["titulo"])
        collect(e.get("lugar", ""))
        for b in e["bullets"]:
            collect(b)
    for e in d["educacion"]:
        collect(e["titulo"])
        collect(e.get("lugar", ""))
    for c in d["cursos"]:
        collect(c["titulo"])

    pending = [text for text in texts if text not in _translate_cache]
    if pending:
        # GoogleTranslator no es thread-safe (guarda estado en el objeto) --
        # una instancia por llamada, no una compartida entre threads.
        def _translate_one(text):
            return GoogleTranslator(source="es", target="en").translate(text)

        with ThreadPoolExecutor(max_workers=8) as pool:
            for text, translated in zip(pending, pool.map(_translate_one, pending)):
                _translate_cache[text] = translated

    def t(text):
        if not text or not text.strip():
            return text
        return _translate_cache.get(text, text)

    d["rol"] = t(d["rol"])
    d["sobre_mi"] = t(d["sobre_mi"])
    d["contacto"]["ubicacion"] = t(d["contacto"].get("ubicacion", ""))
    for e in d["experiencia"]:
        e["titulo"] = t(e["titulo"])
        e["lugar"] = t(e.get("lugar", ""))
        e["bullets"] = [t(b) for b in e["bullets"]]
    for e in d["educacion"]:
        e["titulo"] = t(e["titulo"])
        e["lugar"] = t(e.get("lugar", ""))
    for c in d["cursos"]:
        c["titulo"] = t(c["titulo"])
    return d


def render_contact(c):
    # Texto plano, sin íconos Unicode: algunos ATS no parsean bien glifos
    # fuera del rango básico (el de link 🔗 en particular) y pueden mezclar
    # basura con el teléfono/email.
    parts = []
    for key in ("telefono", "email", "linkedin", "web", "ubicacion"):
        if c.get(key):
            parts.append(f"<span>{escape(c[key])}</span>")
    return ' <span class="sep">|</span> '.join(parts)


def render_skills(skills):
    return "\n".join(f'<div class="skill-tag">{escape(s)}</div>' for s in skills)


def render_experiencia(items):
    html = []
    for e in items:
        bullets = "\n".join(f"<li>{escape(b)}</li>" for b in e["bullets"])
        html.append(f"""
        <div class="exp-entry">
            <div class="exp-head">
                <div class="exp-title">{escape(e['titulo'])}</div>
                <div class="exp-meta">&#9679; {escape(e['fecha'])} &nbsp; &#9679; {escape(e['lugar'])}</div>
            </div>
            <div class="exp-empresa">{escape(e['empresa'])}</div>
            <ul class="bullets">{bullets}</ul>
        </div>
        """)
    return "\n".join(html)


def render_educacion(items):
    html = []
    for e in items:
        html.append(f"""
        <div class="edu-entry">
            <div class="exp-head">
                <div class="exp-title">{escape(e['titulo'])}</div>
                <div class="exp-meta">&#9679; {escape(e['fecha'])} &nbsp; &#9679; {escape(e['lugar'])}</div>
            </div>
            <div class="exp-empresa">{escape(e['institucion'])}</div>
        </div>
        """)
    return "\n".join(html)


def render_cursos(items):
    html = []
    for c in items:
        html.append(f"""
        <div class="curso-item">
            <div class="curso-titulo">{escape(c['titulo'])}</div>
            <div class="curso-inst">{escape(c['institucion'])}</div>
        </div>
        """)
    return "\n".join(html)


def build_html(data, labels=None):
    labels = labels or LABELS["es"]
    foto_html = ""
    foto = data.get("foto") or ""
    if foto.startswith("data:") or (foto and os.path.exists(foto)):
        foto_html = f'<img class="photo" src="{escape(foto, quote=True)}">'

    return f"""
    <html>
    <head><meta charset="utf-8"><style>{CSS}</style></head>
    <body>
        <div class="header">
            <div class="header-left">
                <h1>{escape(data['nombre'])}</h1>
                <div class="rol">{escape(data['rol'])}</div>
                <div class="contact-row">{render_contact(data['contacto'])}</div>
            </div>
            {foto_html}
        </div>

        <div class="columns">
            <div class="col-left">
                <div class="section">
                    <div class="section-title">{escape(labels['web'])}</div>
                    <div class="web-item">
                        <span class="label">{escape(data['portfolio_label'])}</span>
                    </div>
                    <div class="web-item"><a href="{escape(data['portfolio_url'], quote=True)}">{escape(data['portfolio_url'])}</a></div>
                </div>
                <div class="section">
                    <div class="section-title">{escape(labels['habilidades'])}</div>
                    <div class="skills">{render_skills(order_skills(data['habilidades'], data.get('habilidades_orden', 'auto')))}</div>
                </div>
                <div class="section">
                    <div class="section-title">{escape(labels['educacion'])}</div>
                    {render_educacion(data['educacion'])}
                </div>
                <div class="section">
                    <div class="section-title">{escape(labels['cursos'])}</div>
                    <div class="cursos-grid">{render_cursos(data['cursos'])}</div>
                </div>
            </div>

            <div class="col-right">
                <div class="section">
                    <div class="section-title">{escape(labels['sobre_mi'])}</div>
                    <div class="sobre-mi">{escape(data['sobre_mi'])}</div>
                </div>
                <div class="section">
                    <div class="section-title">{escape(labels['experiencia'])}</div>
                    {render_experiencia(data['experiencia'])}
                </div>
            </div>
        </div>
    </body>
    </html>
    """


# ponytail: WeasyPrint necesita GTK nativo en Windows (instalación pesada).
# Si no está, usamos el Chrome/Edge que ya está instalado como motor de PDF
# (mismo CSS, mismo @page → resultado visualmente idéntico).
_BROWSER_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _find_browser():
    for name in ("google-chrome", "chromium", "chrome", "msedge"):
        path = shutil.which(name)
        if path:
            return path
    for path in _BROWSER_PATHS:
        if os.path.exists(path):
            return path
    return None


def _strip_print_chrome(pdf_path):
    """Chrome headless (modo nuevo) ignora --print-to-pdf-no-header y estampa
    fecha/URL/página igual, incluso con --no-margins -- no hay flag de CLI
    confiable para sacarlo. Lo tapamos con un rectángulo blanco: cae dentro
    de los 18mm de @page que el propio CV ya deja vacíos, así que no recorta
    contenido real. Requiere pymupdf; si no está, el header queda (no rompe)."""
    try:
        import fitz
    except ImportError:
        return
    band_pt = 10 * 72 / 25.4  # 10mm en puntos, dentro del margen de @page (18mm)
    doc = fitz.open(pdf_path)
    for page in doc:
        w, h = page.rect.width, page.rect.height
        page.draw_rect(fitz.Rect(0, 0, w, band_pt), color=None, fill=(1, 1, 1), overlay=True)
        page.draw_rect(fitz.Rect(0, h - band_pt, w, h), color=None, fill=(1, 1, 1), overlay=True)
    tmp_path = pdf_path + ".tmp"
    doc.save(tmp_path)
    doc.close()
    os.replace(tmp_path, pdf_path)


def _pdf_via_browser(html_content, output_path):
    browser = _find_browser()
    if not browser:
        raise RuntimeError(
            "No se encontró WeasyPrint ni Chrome/Edge instalado para generar el PDF."
        )
    # El temp file vive en BASE_DIR (no en /tmp) para que rutas relativas como
    # "assets/foto.jpg" resuelvan igual que con weasyprint (base_url=BASE_DIR).
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False,
                                      encoding="utf-8", dir=BASE_DIR) as f:
        f.write(html_content)
        html_path = f.name
    try:
        subprocess.run(
            [browser, "--headless", "--disable-gpu", "--no-margins",
             f"--print-to-pdf={output_path}", f"file:///{html_path}"],
            check=True, capture_output=True, timeout=30,
        )
        _strip_print_chrome(output_path)
    finally:
        try:
            os.remove(html_path)
        except OSError:
            pass  # ponytail: Windows a veces todavía tiene el archivo abierto; no es motivo para fallar el export


def make_pdf(data, labels, filename):
    output_path = os.path.join(BASE_DIR, filename)
    html_content = build_html(data, labels)
    try:
        # ponytail: en Windows, WeasyPrint sin GTK falla con OSError al importar
        # (no ImportError) -- por eso el catch cubre ambos.
        from weasyprint import HTML
        HTML(string=html_content, base_url=BASE_DIR).write_pdf(output_path)
    except (ImportError, OSError):
        _pdf_via_browser(html_content, output_path)
    print(f"PDF generado: {output_path}")
    return output_path


def _selfcheck():
    skills = ["Github Actions", "Git", "SQL", "CSS", ".NET Core/Framework", "Vite", "Agile"]

    assert order_skills(skills, "manual") == skills

    packed = order_skills(skills, "auto")
    assert sorted(packed) == sorted(skills)  # mismo conjunto, solo cambia el orden

    # Simula el wrap greedy de CSS sobre el orden que devolvimos: ninguna fila
    # debería superar el ancho disponible (si esto falla, el packing está mal).
    row_w = 0
    for s in packed:
        w = _tag_width_px(s)
        needed = w if row_w == 0 else w + _SKILLS_GAP_PX
        row_w = w if row_w + needed > _SKILLS_ROW_WIDTH_PX and row_w > 0 else row_w + needed
        assert row_w <= _SKILLS_ROW_WIDTH_PX + 0.01

    print("selfcheck ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selfcheck" in args:
        _selfcheck()
        sys.exit()
    data = load_data()
    make_pdf(data, LABELS["es"], "CV-generado.pdf")
    if "--en" in args:
        make_pdf(translate_data(data), LABELS["en"], "CV-generado-en.pdf")
