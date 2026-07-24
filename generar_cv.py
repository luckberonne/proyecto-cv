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
import re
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
    "plantilla": "clasico",  # clasico (default) | moderno | minimalista | compacto | elegante
    "layout_columnas": "dos",  # "dos" (default) | "una"
    "layout_sidebar": "derecha",  # "izquierda" | "derecha" (default) -- solo aplica si layout_columnas="dos"
    "color_acento": "",  # hex (ej "#2f6fed") o "" = el color de la plantilla
    "fuente": "",  # clave de _FUENTES o "" = la fuente de la plantilla
    "tamano_letra": "normal",  # "pequeno" | "normal" (default) | "grande"
    "foto_tamano": "normal",  # "pequena" (48px) | "normal" (64px, default) | "grande" (88px)
    "foto": "",  # ruta a tu foto, ej "assets/foto.jpg" (dejar "" para no mostrar foto)
    # Este DATA es solo el seed que se usa si NO existe data.json (ver load_data()
    # más abajo) -- data.json está en .gitignore, así que tus datos reales de
    # contacto viven ahí (o los cargás una vez desde la interfaz web) y nunca
    # quedan en el código fuente versionado.
    "contacto": {
        "telefono": "",
        "email": "",
        "linkedin": "",
        "web": "",
        "ubicacion": "",
    },
    "sobre_mi": (
        "Desarrollador fullstack con más de 5 años de experiencia construyendo "
        "y optimizando soluciones para banca y entornos B2B. Me especializo en "
        "resolver problemas complejos, mejorar el rendimiento de las aplicaciones "
        "y escribir código mantenible, incorporando nuevas tecnologías de forma "
        "continua."
    ),
    "webs": [
        {"label": "Portfolio", "url": "https://www.lucasberonne.com.ar/"},
    ],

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

# ============================================================
# PLANTILLAS -- misma estructura HTML para las 5 (así el ATS-safety y el
# empaquetado de habilidades no hay que rehacerlos por plantilla); lo que
# cambia es color, fuente, y el estilo de tags/títulos de sección.
# "clasico" es la default/principal -- reproduce el diseño original exacto.
# ============================================================

TEMPLATES = {
    "clasico": {
        "label": "Clásico",
        "font": "'Liberation Sans', Arial, sans-serif",
        "accent": "#2f6fed",
        "text_dark": "#16181d",
        "text_body": "#1f2328",
        "text2": "#33373d",
        "muted": "#6b7076",
        "title_muted": "#8a8f98",
        "divider": "#d9dce1",
        "radius": "5px",
        "tag_style": "outline",
        "title_style": "caps_bar",
        "scale": 1.0,
    },
    "moderno": {
        "label": "Moderno",
        "font": "'Liberation Sans', Arial, sans-serif",
        "accent": "#4f46e5",
        "text_dark": "#16181d",
        "text_body": "#1f2328",
        "text2": "#33373d",
        "muted": "#6b7076",
        "title_muted": "#4f46e5",
        "divider": "#dfe1f5",
        "radius": "20px",
        "tag_style": "solid",
        "title_style": "color_bar",
        "sidebar_bg": "#f4f5ff",
        "scale": 1.0,
    },
    "minimalista": {
        "label": "Minimalista",
        "font": "'Liberation Sans', Arial, sans-serif",
        "accent": "#334155",
        "text_dark": "#0f172a",
        "text_body": "#1f2937",
        "text2": "#334155",
        "muted": "#64748b",
        "title_muted": "#475569",
        "divider": "#e2e8f0",
        "radius": "0px",
        "tag_style": "plain",
        "title_style": "plain_bar",
        "scale": 1.0,
    },
    "compacto": {
        "label": "Compacto",
        "font": "'Liberation Sans', Arial, sans-serif",
        "accent": "#0f766e",
        "text_dark": "#16181d",
        "text_body": "#1f2328",
        "text2": "#33373d",
        "muted": "#6b7076",
        "title_muted": "#8a8f98",
        "divider": "#d9dce1",
        "radius": "4px",
        "tag_style": "outline",
        "title_style": "caps_bar",
        "scale": 0.88,
    },
    "elegante": {
        "label": "Elegante",
        "font": "Georgia, 'Times New Roman', serif",
        "accent": "#7c2d3a",
        "text_dark": "#241f1a",
        "text_body": "#2a2420",
        "text2": "#3a332c",
        "muted": "#7a6f65",
        "title_muted": "#7c2d3a",
        "divider": "#e6ddd3",
        "radius": "0px",
        "tag_style": "plain",
        "title_style": "serif_caps",
        "scale": 1.0,
    },
}


# Overrides opcionales sobre la plantilla elegida (independientes de cuál sea):
# color de acento, fuente y tamaño de letra. Viven en DATA como
# "color_acento" (hex o "" = el de la plantilla), "fuente" (clave de
# _FUENTES o "" = el de la plantilla) y "tamano_letra".
_FUENTES = {
    "arial": "Arial, 'Liberation Sans', sans-serif",
    "verdana": "Verdana, Geneva, sans-serif",
    "georgia": "Georgia, 'Times New Roman', serif",
    "courier": "'Courier New', Courier, monospace",
}
_TAMANO_SCALE = {"pequeno": 0.9, "normal": 1.0, "grande": 1.1}
_FOTO_PX = {"pequena": 48, "normal": 64, "grande": 88}


def _tint(hex_color, white_ratio=0.88):
    """Mezcla un color con blanco (para el panel de sidebar de "moderno" cuando
    se personaliza el acento -- si no, el panel quedaría con el tinte índigo
    original sin importar qué color elija el usuario)."""
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    mix = lambda c: round(c * (1 - white_ratio) + 255 * white_ratio)
    return f"#{mix(r):02x}{mix(g):02x}{mix(b):02x}"


def _effective_template(data, base):
    t = dict(base)

    accent = data.get("color_acento") or ""
    if accent:
        if t.get("title_muted") == t["accent"]:  # plantillas donde el título usa el acento (moderno, elegante)
            t["title_muted"] = accent
        if t.get("sidebar_bg"):
            t["sidebar_bg"] = _tint(accent)
        t["accent"] = accent

    fuente = data.get("fuente") or ""
    if fuente in _FUENTES:
        t["font"] = _FUENTES[fuente]

    tamano = data.get("tamano_letra", "normal")
    t["scale"] = t.get("scale", 1.0) * _TAMANO_SCALE.get(tamano, 1.0)

    t["foto_px"] = _FOTO_PX.get(data.get("foto_tamano", "normal"), 64)

    return t


def _template_css(t):
    s = t.get("scale", 1.0)
    accent, font = t["accent"], t["font"]
    text_dark, text_body, text2 = t["text_dark"], t["text_body"], t["text2"]
    muted, title_muted, divider, radius = t["muted"], t["title_muted"], t["divider"], t["radius"]
    foto_px = t.get("foto_px", 64)

    sidebar_bg = t.get("sidebar_bg")
    sidebar_css = f"background:{sidebar_bg};border-radius:10px;padding:12px;margin-top:-4px;" if sidebar_bg else ""
    sidebar_border = "none" if sidebar_bg else f"1px solid {divider}"

    tag_style = t.get("tag_style", "outline")
    if tag_style == "solid":
        tag_css = f"border:none;border-radius:{radius};padding:{3*s:.2f}px {10*s:.2f}px;background:{accent}22;color:{accent};font-weight:600;"
    elif tag_style == "plain":
        tag_css = "border:none;padding:0;background:transparent;"
    else:  # "outline"
        tag_css = f"border:1px solid {divider};border-radius:{radius};padding:{3*s:.2f}px {7*s:.2f}px;background:transparent;"

    title_style = t.get("title_style", "caps_bar")
    if title_style == "color_bar":
        title_css = f"text-transform:uppercase;letter-spacing:0.5px;border-left:3px solid {accent};border-bottom:none;padding:1px 0 1px {8*s:.2f}px;color:{title_muted};font-weight:700;"
    elif title_style == "plain_bar":
        title_css = f"text-transform:none;letter-spacing:0;border-bottom:1px solid {divider};padding-bottom:{4*s:.2f}px;color:{title_muted};font-weight:600;"
    elif title_style == "serif_caps":
        title_css = f"text-transform:uppercase;letter-spacing:1.6px;border-bottom:1px solid {accent};padding-bottom:{4*s:.2f}px;color:{accent};font-weight:600;font-variant:small-caps;"
    else:  # "caps_bar"
        title_css = f"text-transform:uppercase;letter-spacing:0.7px;border-bottom:1px solid {divider};padding-bottom:{4*s:.2f}px;color:{title_muted};font-weight:700;"

    return f"""
@page {{ size: A4; margin: 18mm 15mm; }}
* {{ box-sizing: border-box; }}
body {{
    font-family: {font};
    color: {text_body};
    font-size: {9.6*s:.2f}pt;
    line-height: 1.31;
}}
/* @page margin (arriba) solo lo respetan los motores de impresión/PDF -- un
navegador normal la ignora en pantalla. Este padding replica ese margen SOLO
para la vista previa en pantalla (editor web); al exportar corre bajo media
print/PDF, donde este bloque no aplica y @page sigue siendo la única fuente
de margen (evita duplicarlo página tras página en un CV de 2+ hojas). */
@media screen {{
    body {{ padding: 18mm 15mm; box-sizing: border-box; }}
}}
.header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 1px solid {divider};
    padding-bottom: {7*s:.2f}px;
    margin-bottom: {9*s:.2f}px;
}}
.header-left h1 {{
    font-size: {21.8*s:.2f}pt;
    font-weight: 800;
    letter-spacing: 0.3px;
    margin: 0 0 2px 0;
    color: {text_dark};
}}
.header-left .rol {{
    color: {accent};
    font-size: {11.5*s:.2f}pt;
    font-weight: 600;
    margin: 0 0 7px 0;
}}
.contact-row {{
    font-size: {8.75*s:.2f}pt;
    color: {muted};
    line-height: 1.6;
}}
.contact-row span {{ white-space: nowrap; }}
.contact-row .sep {{ color: {divider}; white-space: normal; }}
.contact-row a {{ color: inherit; text-decoration: none; }}
.photo {{
    width: {foto_px}px;
    height: {foto_px}px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
    margin-left: 16px;
}}
.columns {{
    display: flex;
    gap: 20px;
}}
/* .col-side es el panel angosto (35%) -- puede ir a la izquierda o a la
derecha según layout_sidebar; el borde/padding divisorio se invierte con
el modificador .side-right para que siempre quede pegado al panel ancho. */
.col-side {{
    width: 35%;
    border-right: {sidebar_border};
    padding-right: 14px;
    {sidebar_css}
}}
.col-side.side-right {{
    border-right: none;
    border-left: {sidebar_border};
    padding-right: 0;
    padding-left: 14px;
}}
.col-main {{
    width: 65%;
}}
.section-title {{
    font-size: {8.75*s:.2f}pt;
    margin: 0 0 7px 0;
    /* Nunca dejar el título de sección solo al pie de una página con su
    contenido en la siguiente (título huérfano). */
    page-break-after: avoid;
    break-after: avoid;
    {title_css}
}}
/* Cada sección se mantiene entera en una página: si no entra en lo que queda,
se mueve completa a la siguiente en vez de partir título/contenido. Una sección
más alta que una hoja (ej. Experiencia larga) igual parte, pero entre entradas
-- cada .exp-entry/.edu-entry/.curso-item tiene su propio page-break-inside. */
.section {{ margin-bottom: {13*s:.2f}px; page-break-inside: avoid; break-inside: avoid; }}
.sobre-mi {{ font-size: {9.3*s:.2f}pt; color: {text2}; text-align: justify; white-space: pre-line; }}
.web-entry:not(:last-child) {{ margin-bottom: {8*s:.2f}px; }}
.web-item {{ display: flex; align-items: center; gap: 6px; font-size: {9*s:.2f}pt; }}
.web-item .label {{ font-weight: 600; }}
.web-item a {{ color: {accent}; text-decoration: none; word-break: break-all; }}
.skills {{ display: flex; flex-wrap: wrap; gap: 5px; }}
.skill-tag {{
    font-size: {8.35*s:.2f}pt;
    color: {text2};
    white-space: nowrap;
    {tag_css}
}}
.skill-tag:not(:last-child)::after {{ content: "{',' if tag_style == 'plain' else ''}"; }}
.exp-entry, .edu-entry {{ margin-bottom: {10*s:.2f}px; page-break-inside: avoid; }}
.exp-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: nowrap;
    gap: 8px;
}}
.exp-title {{ font-weight: 700; font-size: {10*s:.2f}pt; color: {text_dark}; flex: 1 1 auto; min-width: 0; }}
.exp-meta {{ font-size: {8.2*s:.2f}pt; color: {muted}; white-space: nowrap; flex: 0 0 auto; }}
.exp-empresa {{ color: {accent}; font-weight: 600; font-size: {9.35*s:.2f}pt; margin: 1px 0 4px 0; }}
ul.bullets {{ margin: 4px 0 0 0; padding-left: 14px; }}
ul.bullets li {{ margin-bottom: 2px; font-size: {9*s:.2f}pt; color: {text2}; }}
.cursos-grid {{
    display: flex;
    flex-wrap: wrap;
    gap: 7px 16px;
}}
.curso-item {{ width: 46%; margin-bottom: 6px; page-break-inside: avoid; }}
.curso-titulo {{ color: {accent}; font-weight: 600; font-size: {9*s:.2f}pt; }}
.curso-inst {{ color: {muted}; font-size: {8.2*s:.2f}pt; }}

/* .col-side es angosto (35%): apilar en 1 sola columna en vez de 2.
En layout_columnas="una" no se usa .col-side (va todo en .stack, a todo
el ancho), así que esas secciones quedan con el estilo "ancho" de siempre. */
.col-side .exp-head {{ flex-direction: column; align-items: flex-start; gap: 1px; }}
.col-side .exp-meta {{ margin-top: 1px; }}
.col-side .cursos-grid {{ flex-direction: column; gap: 6px; }}
.col-side .curso-item {{ width: 100%; }}
"""


def load_data():
    """DATA es el valor semilla; data.json (si existe) manda -- lo escribe la web."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.loads(json.dumps(DATA))  # copia: nadie debe mutar la constante semilla

    # Compat: data.json viejos guardaban un solo link (portfolio_label/url)
    # en vez de la lista "webs". Se migra una sola vez, en memoria.
    if "webs" not in data and (data.get("portfolio_label") or data.get("portfolio_url")):
        data["webs"] = [{"label": data.pop("portfolio_label", ""), "url": data.pop("portfolio_url", "")}]

    return data


def save_data(data):
    # Red de seguridad: antes de pisar data.json, guardar el anterior como .bak.
    # Si un guardado manda datos incompletos (o un bug), el .bak permite recuperar.
    if os.path.exists(DATA_FILE):
        try:
            shutil.copy2(DATA_FILE, DATA_FILE + ".bak")
        except OSError:
            pass  # el backup es best-effort, no debe impedir guardar
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# Títulos de sección por idioma (el resto del contenido vive en DATA).
LABELS = {
    "es": {"web": "Web", "habilidades": "Habilidades", "educacion": "Educación",
           "cursos": "Cursos", "sobre_mi": "Sobre mí", "experiencia": "Experiencia"},
    "en": {"web": "Web", "habilidades": "Skills", "educacion": "Education",
           "cursos": "Courses", "sobre_mi": "About me", "experiencia": "Experience"},
}


# Ancho real (en px a 96dpi) del contenedor .skills, medido renderizando la
# página: A4 210mm - 15mm*2 de margen = 180mm de contenido (~680px).
# NARROW = dentro de .col-side (35% de eso, menos su padding). WIDE = en
# .stack, layout_columnas="una" (el ancho completo). ponytail: si cambiás
# anchos de columna o de página, volvé a medir (build_html + un
# screenshot/dump-dom con .skills.clientWidth).
_SKILLS_ROW_WIDTH_NARROW_PX = 216
_SKILLS_ROW_WIDTH_WIDE_PX = 680
_SKILL_TAG_PAD_PX = 16  # padding horizontal (7px*2) + borde (1px*2)
_SKILLS_GAP_PX = 5


def _tag_width_px(text):
    try:
        import fitz  # PyMuPDF: métrica real de Helvetica (compatible con Arial/Liberation Sans)
        text_w_pt = fitz.get_text_length(text, fontname="helv", fontsize=8.35)
        return text_w_pt * 96 / 72 + _SKILL_TAG_PAD_PX
    except ImportError:
        return len(text) * 5.2 + _SKILL_TAG_PAD_PX  # aproximación burda sin pymupdf


def order_skills(skills, mode="auto", row_width_px=_SKILLS_ROW_WIDTH_NARROW_PX):
    """"manual": respeta el orden guardado (el de los botones ↑↓ del editor).
    "auto": empaquetado real por fila (best-fit decreasing) para maximizar el
    aprovechamiento lateral -- no es solo ordenar, es armar cada fila con la
    combinación de tags que más la llena antes de pasar a la siguiente.
    row_width_px: ancho real del contenedor -- distinto en .col-side (2
    columnas) que en .stack (1 columna, ver _SKILLS_ROW_WIDTH_*_PX)."""
    if mode == "manual" or not skills:
        return list(skills)

    remaining = [(s, _tag_width_px(s)) for s in skills]
    rows = []
    while remaining:
        remaining.sort(key=lambda item: -item[1])
        row, space, i = [], row_width_px, 0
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


_MD_LINK_RE = re.compile(r"^\[([^\]]+)\]\((\S+)\)$")


def _linkify(text):
    """Acepta una URL pegada tal cual o un link estilo Markdown
    "[texto](url)" -- en los dos casos devuelve un <a href> real y
    funcional. Si no matchea ninguno de los dos, lo deja como texto plano
    (por si alguien pone "a definir" en vez de un link)."""
    text = (text or "").strip()
    if not text:
        return ""
    m = _MD_LINK_RE.match(text)
    if m:
        label, url = m.group(1), m.group(2)
    elif text.startswith(("http://", "https://")):
        label, url = text, text
    else:
        return escape(text)
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def _whatsapp_link(phone):
    """wa.me/<solo dígitos, con código de país> -- sin mensaje predefinido."""
    digits = re.sub(r"\D", "", phone or "")
    if not digits:
        return escape(phone or "")
    return f'<a href="https://wa.me/{digits}">{escape(phone)}</a>'


def export_filename(nombre, lang="es"):
    """Nombre del PDF descargado: PrimerNombrePrimerApellido-CV.pdf (es) o
    -Resume.pdf (en). Toma la 1ª y la última palabra del campo nombre e ignora
    lo del medio (segundos nombres/apellidos): "Lucas Ariel Beronne" -> LucasBeronne.
    ponytail: heurística 1ª+última palabra -- un nombre con 2 apellidos
    ("Nombre Apellido1 Apellido2") tomaría Apellido2; alcanza para el caso de uso."""
    palabras = re.sub(r"[^\w\s]", "", nombre or "").split()
    if len(palabras) >= 2:
        base = palabras[0].capitalize() + palabras[-1].capitalize()
    elif palabras:
        base = palabras[0].capitalize()
    else:
        base = ""
    sufijo = "Resume" if lang == "en" else "CV"
    stem = f"{base}-{sufijo}" if base else sufijo
    return f"{stem}.pdf"


def render_contact(c):
    # Texto plano, sin íconos Unicode: algunos ATS no parsean bien glifos
    # fuera del rango básico (el de link 🔗 en particular) y pueden mezclar
    # basura con el teléfono/email. Teléfono (WhatsApp), LinkedIn y sitio web
    # sí quedan como hipervínculo real, el resto no son links.
    parts = []
    for key in ("telefono", "email", "linkedin", "web", "ubicacion"):
        val = c.get(key)
        if not val:
            continue
        if key == "telefono":
            content = _whatsapp_link(val)
        elif key in ("linkedin", "web"):
            content = _linkify(val)
        else:
            content = escape(val)
        parts.append(f"<span>{content}</span>")
    return ' <span class="sep">|</span> '.join(parts)


def render_skills(skills):
    return "\n".join(f'<div class="skill-tag">{escape(s)}</div>' for s in skills)


def _meta_line(*fields):
    """Une fecha/lugar (los que estén presentes) con el bullet ● -- si una entrada
    de un data.json viejo/editado a mano no trae 'fecha' o 'lugar', no rompe ni
    deja un "●  ●" colgando; simplemente muestra lo que hay."""
    parts = [escape(f) for f in fields if (f or "").strip()]
    return " &nbsp; ".join(f"&#9679; {p}" for p in parts)


def render_experiencia(items):
    html = []
    for e in items:
        bullets = "\n".join(f"<li>{escape(b)}</li>" for b in e.get("bullets", []))
        html.append(f"""
        <div class="exp-entry">
            <div class="exp-head">
                <div class="exp-title">{escape(e.get('titulo', ''))}</div>
                <div class="exp-meta">{_meta_line(e.get('fecha'), e.get('lugar'))}</div>
            </div>
            <div class="exp-empresa">{escape(e.get('empresa', ''))}</div>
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
                <div class="exp-title">{escape(e.get('titulo', ''))}</div>
                <div class="exp-meta">{_meta_line(e.get('fecha'), e.get('lugar'))}</div>
            </div>
            <div class="exp-empresa">{escape(e.get('institucion', ''))}</div>
        </div>
        """)
    return "\n".join(html)


def render_cursos(items):
    html = []
    for c in items:
        html.append(f"""
        <div class="curso-item">
            <div class="curso-titulo">{escape(c.get('titulo', ''))}</div>
            <div class="curso-inst">{escape(c.get('institucion', ''))}</div>
        </div>
        """)
    return "\n".join(html)


def render_webs(items):
    html = []
    for w in items:
        label, url = (w.get("label") or "").strip(), (w.get("url") or "").strip()
        parts = []
        if label:
            parts.append(f'<div class="web-item"><span class="label">{escape(label)}</span></div>')
        if url:
            parts.append(f'<div class="web-item">{_linkify(url)}</div>')
        if parts:
            html.append(f'<div class="web-entry">{"".join(parts)}</div>')
    return "\n".join(html)


def build_html(data, labels=None):
    labels = labels or LABELS["es"]
    foto_html = ""
    foto = data.get("foto") or ""
    if foto.startswith("data:") or (foto and os.path.exists(foto)):
        foto_html = f'<img class="photo" src="{escape(foto, quote=True)}">'

    template = TEMPLATES.get(data.get("plantilla", "clasico"), TEMPLATES["clasico"])
    css = _template_css(_effective_template(data, template))

    layout = data.get("layout_columnas", "dos")  # "dos" | "una"
    sidebar_pos = data.get("layout_sidebar", "derecha")  # "izquierda" | "derecha"
    skills_row_px = _SKILLS_ROW_WIDTH_WIDE_PX if layout == "una" else _SKILLS_ROW_WIDTH_NARROW_PX
    skills_html = render_skills(order_skills(
        data.get("habilidades") or [], data.get("habilidades_orden", "auto"), skills_row_px))

    # Una sección sin contenido no se muestra (ni el título) -- nada de
    # "EXPERIENCIA" o "CURSOS" vacíos colgando sin nada abajo.
    webs = [w for w in data.get("webs", []) if (w.get("label") or "").strip() or (w.get("url") or "").strip()]
    web_block = ""
    if webs:
        web_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['web'])}</div>
            {render_webs(webs)}
        </div>"""

    habilidades_block = ""
    if data.get("habilidades"):
        habilidades_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['habilidades'])}</div>
            <div class="skills">{skills_html}</div>
        </div>"""

    educacion_block = ""
    if data.get("educacion"):
        educacion_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['educacion'])}</div>
            {render_educacion(data['educacion'])}
        </div>"""

    cursos_block = ""
    if data.get("cursos"):
        cursos_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['cursos'])}</div>
            <div class="cursos-grid">{render_cursos(data['cursos'])}</div>
        </div>"""

    sobre_mi_block = ""
    if (data.get("sobre_mi") or "").strip():
        sobre_mi_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['sobre_mi'])}</div>
            <div class="sobre-mi">{escape(data['sobre_mi'])}</div>
        </div>"""

    experiencia_block = ""
    if data.get("experiencia"):
        experiencia_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels['experiencia'])}</div>
            {render_experiencia(data['experiencia'])}
        </div>"""

    side_blocks = web_block + habilidades_block + educacion_block + cursos_block
    main_blocks = sobre_mi_block + experiencia_block

    if layout == "una":
        body_html = f'<div class="stack">{sobre_mi_block}{experiencia_block}{habilidades_block}{educacion_block}{cursos_block}{web_block}</div>'
    elif sidebar_pos == "derecha":
        body_html = f"""
        <div class="columns">
            <div class="col-main">{main_blocks}</div>
            <div class="col-side side-right">{side_blocks}</div>
        </div>"""
    else:
        body_html = f"""
        <div class="columns">
            <div class="col-side">{side_blocks}</div>
            <div class="col-main">{main_blocks}</div>
        </div>"""

    return f"""
    <html>
    <head><meta charset="utf-8"><style>{css}</style></head>
    <body>
        <div class="header">
            <div class="header-left">
                <h1>{escape(data.get('nombre', ''))}</h1>
                <div class="rol">{escape(data.get('rol', ''))}</div>
                <div class="contact-row">{render_contact(data.get('contacto') or {})}</div>
            </div>
            {foto_html}
        </div>
        {body_html}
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
        row_w = w if row_w + needed > _SKILLS_ROW_WIDTH_NARROW_PX and row_w > 0 else row_w + needed
        assert row_w <= _SKILLS_ROW_WIDTH_NARROW_PX + 0.01

    packed_wide = order_skills(skills, "auto", row_width_px=_SKILLS_ROW_WIDTH_WIDE_PX)
    assert sorted(packed_wide) == sorted(skills)

    # build_html no debe romper con un data.json incompleto (editado a mano o de
    # una versión vieja) al que le falten claves opcionales.
    minimo = {"experiencia": [{"titulo": "T", "empresa": "E", "bullets": ["b"]}],
              "educacion": [{"titulo": "T", "institucion": "I"}],
              "cursos": [{"titulo": "C"}]}
    html = build_html(minimo)
    assert "T" in html and "&#9679;  &nbsp; &#9679;" not in html  # sin meta vacía colgando

    assert export_filename("LUCAS ARIEL BERONNE", "es") == "LucasBeronne-CV.pdf"
    assert export_filename("LUCAS ARIEL BERONNE", "en") == "LucasBeronne-Resume.pdf"
    assert export_filename("Lucas Beronne", "es") == "LucasBeronne-CV.pdf"
    assert export_filename("Lucas", "es") == "Lucas-CV.pdf"
    assert export_filename("", "es") == "CV.pdf"
    assert export_filename("", "en") == "Resume.pdf"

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
