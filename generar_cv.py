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
import threading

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
    # más abajo). Tus datos reales viven en data.json (versionado en el repo);
    # los de contacto quedan vacíos acá para no duplicarlos en el código.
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
        {"titulo": "DevOps, integración y agilidad continua", "institucion": "U.T.N. - Centro e-learning"},
        {"titulo": "Ciberseguridad", "institucion": "I.T.B.A. - Instituto Tecnológico"},
    ],

    "idiomas": [
        {"idioma": "Inglés", "nivel": "Intermedio (B2)", "institucion": "AACI Asociación de Cultura Inglesa"},
    ],

    # Traducciones al inglés escritas a mano (texto en español -> en inglés);
    # mandan sobre la traducción automática. Se editan en la pestaña "Traducción".
    "traducciones": {},

    # Variantes del CV (ver apply_version): {"Backend": {"rol": ..., "sobre_mi": ..., "habilidades": [...]}}
    "versiones": {},
    "version_activa": "",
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
# "lang" va al <html lang> del PDF y "doc" al título del documento.
LABELS = {
    "es": {"web": "Web", "habilidades": "Habilidades", "educacion": "Educación",
           "cursos": "Cursos", "idiomas": "Idiomas", "sobre_mi": "Sobre mí",
           "experiencia": "Experiencia", "lang": "es", "doc": "CV"},
    "en": {"web": "Web", "habilidades": "Skills", "educacion": "Education",
           "cursos": "Courses", "idiomas": "Languages", "sobre_mi": "About me",
           "experiencia": "Experience", "lang": "en", "doc": "Resume"},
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
        import pymupdf as fitz  # PyMuPDF: métrica real de Helvetica (compatible con Arial/Liberation Sans)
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


# ============================================================
# TRADUCCIÓN es -> en
# ============================================================
# Cadena de proveedores: se prueba cada texto con el primero disponible y,
# si falla, con el siguiente. Sin dependencias (urllib, stdlib).
#   1. DeepL       -- solo si está DEEPL_API_KEY (API oficial, plan Free de
#                     500.000 caracteres/mes; la opción más estable y la de
#                     mejor calidad).
#   2. Google      -- endpoint público sin key. Google lo bloquea por IP de
#                     vez en cuando (429 / captcha), y por eso se rompía el
#                     toggle EN: antes era el único proveedor.
#   3. MyMemory    -- API pública sin key (5.000 caracteres/día; 50.000 si se
#                     define MYMEMORY_EMAIL). Respaldo cuando Google corta.
# Un proveedor que devuelve 429/403/cupo agotado queda "en pausa" unos
# minutos: no se lo vuelve a golpear en cada texto ni en cada vista previa.
TRANSLATE_CACHE_FILE = os.path.join(BASE_DIR, ".translate_cache.json")
_TRANSLATE_TIMEOUT = 10  # segundos por pedido HTTP
_PROVIDER_COOLDOWN_BLOCKED = 600  # 429/403/cupo: 10 min sin usar ese proveedor
_PROVIDER_COOLDOWN_ERROR = 30  # timeout/red/respuesta rara: 30 s
_MYMEMORY_MAX_BYTES = 450  # MyMemory rechaza pedidos de más de 500 bytes

_translate_cache = None  # dict texto_es -> texto_en; se carga del disco la 1ra vez
_translate_lock = threading.Lock()
_provider_paused_until = {}  # nombre -> time.monotonic() hasta el que se saltea


class TranslateError(RuntimeError):
    """No se pudo traducir nada (sin internet o todos los proveedores caídos)."""


class _ProviderBlocked(Exception):
    """El proveedor rechazó el pedido por límite/cupo -- pausarlo un rato."""


def _http_json(url, form=None, headers=None):
    import urllib.error
    import urllib.parse
    import urllib.request

    body = urllib.parse.urlencode(form).encode() if form is not None else None
    req = urllib.request.Request(url, data=body, headers={"User-Agent": "cv-generator/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=_TRANSLATE_TIMEOUT) as res:
            return json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        if err.code in (403, 429, 456):  # 456 = cupo agotado en DeepL
            raise _ProviderBlocked(f"HTTP {err.code}") from err
        raise


def _translate_deepl(text):
    key = os.environ["DEEPL_API_KEY"]
    host = "api-free.deepl.com" if key.endswith(":fx") else "api.deepl.com"
    res = _http_json(f"https://{host}/v2/translate",
                     {"text": text, "source_lang": "ES", "target_lang": "EN-US"},
                     headers={"Authorization": f"DeepL-Auth-Key {key}"})
    return res["translations"][0]["text"]


def _translate_google(text):
    # POST (no GET) para que un "Sobre mí" largo no rompa el largo máximo de URL.
    res = _http_json("https://translate.googleapis.com/translate_a/single?client=gtx&sl=es&tl=en&dt=t",
                     {"q": text})
    return "".join(seg[0] for seg in res[0] if seg and seg[0])


def _split_for_limit(text, max_bytes):
    """Parte text en trozos de <= max_bytes (UTF-8) cortando por párrafo y
    después por oración; los separadores quedan dentro de los trozos, así
    al unir las traducciones se conservan los saltos de línea."""
    if len(text.encode()) <= max_bytes:
        return [text]
    pieces = re.split(r"(?<=\n)|(?<=[.!?;:])(?=\s)", text)
    chunks, current = [], ""
    for piece in pieces:
        while len(piece.encode()) > max_bytes:  # una sola oración gigante: cortar por palabras
            cut = piece[:max_bytes // 2].rfind(" ")
            cut = cut if cut > 0 else max_bytes // 2
            pieces_head, piece = piece[:cut], piece[cut:]
            if current:
                chunks.append(current)
                current = ""
            chunks.append(pieces_head)
        if current and len((current + piece).encode()) > max_bytes:
            chunks.append(current)
            current = ""
        current += piece
    if current:
        chunks.append(current)
    return chunks


def _translate_mymemory(text):
    out = []
    for chunk in _split_for_limit(text, _MYMEMORY_MAX_BYTES):
        if not chunk.strip():
            out.append(chunk)
            continue
        params = {"q": chunk.strip(), "langpair": "es|en"}
        if os.environ.get("MYMEMORY_EMAIL"):
            params["de"] = os.environ["MYMEMORY_EMAIL"]
        import urllib.parse
        res = _http_json("https://api.mymemory.translated.net/get?" + urllib.parse.urlencode(params))
        status = str(res.get("responseStatus"))
        if res.get("quotaFinished") or status in ("403", "429"):
            raise _ProviderBlocked(res.get("responseDetails") or f"status {status}")
        if status != "200":
            raise RuntimeError(res.get("responseDetails") or f"status {status}")
        # Conservar el espacio/salto que rodeaba al trozo (MyMemory lo recorta).
        lead = chunk[:len(chunk) - len(chunk.lstrip())]
        trail = chunk[len(chunk.rstrip()):]
        out.append(lead + _mymemory_best(res) + trail)
    return "".join(out)


def _mymemory_best(res):
    """La "mejor" respuesta de MyMemory a veces es un parecido de su memoria
    de traducciones humanas que no es lo mismo ("Intermedio (B2)" -> "DELF - B2").
    Se usa la de memoria solo si es exacta; si no, la traducción automática."""
    matches = res.get("matches") or []
    exact = [m for m in matches if m.get("created-by") != "MT!" and float(m.get("match") or 0) >= 0.99]
    machine = [m for m in matches if m.get("created-by") == "MT!"]
    for m in exact + machine:
        if (m.get("translation") or "").strip():
            return m["translation"]
    return res["responseData"]["translatedText"]


def _translate_providers():
    providers = []
    if os.environ.get("DEEPL_API_KEY"):
        providers.append(("deepl", _translate_deepl))
    providers.append(("google", _translate_google))
    providers.append(("mymemory", _translate_mymemory))
    return providers


def _translate_text(text):
    """Traduce un texto probando los proveedores en orden. Devuelve
    (traducción, None) o (None, último_error)."""
    import time

    last_err = None
    for name, fn in _translate_providers():
        if _provider_paused_until.get(name, 0) > time.monotonic():
            continue
        try:
            result = fn(text)
        except _ProviderBlocked as err:
            _provider_paused_until[name] = time.monotonic() + _PROVIDER_COOLDOWN_BLOCKED
            last_err = f"{name}: bloqueado ({err})"
            print(f"[generar_cv] {last_err} -- se pausa {_PROVIDER_COOLDOWN_BLOCKED // 60} min")
            continue
        except Exception as err:
            _provider_paused_until[name] = time.monotonic() + _PROVIDER_COOLDOWN_ERROR
            last_err = f"{name}: {err}"
            print(f"[generar_cv] {last_err}")
            continue
        if result and result.strip():
            # Algunos proveedores devuelven "cybersecurity" para "Ciberseguridad":
            # respetar la mayúscula inicial del original (títulos, cursos).
            if text.lstrip()[:1].isupper() and result.lstrip()[:1].islower():
                i = len(result) - len(result.lstrip())
                result = result[:i] + result[i].upper() + result[i + 1:]
            return result, None
        last_err = f"{name}: respuesta vacía"
    return None, last_err or "no hay proveedores de traducción disponibles"


def _load_translate_cache():
    global _translate_cache
    if _translate_cache is None:
        try:
            with open(TRANSLATE_CACHE_FILE, encoding="utf-8") as f:
                loaded = json.load(f)
            _translate_cache = loaded if isinstance(loaded, dict) else {}
        except (OSError, ValueError):
            _translate_cache = {}
    return _translate_cache


def _save_translate_cache():
    # Escritura atómica (tmp + replace): dos workers de gunicorn guardando a la
    # vez no pueden dejar un JSON a medio escribir.
    try:
        fd, tmp = tempfile.mkstemp(dir=BASE_DIR, prefix=".translate_cache.", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(_translate_cache, f, ensure_ascii=False, indent=0, sort_keys=True)
        os.replace(tmp, TRANSLATE_CACHE_FILE)
    except OSError as err:  # disco de solo lectura, etc.: el caché en memoria alcanza
        print(f"[generar_cv] no se pudo guardar el caché de traducción: {err}")


def translatable_texts(data):
    """[(sección, texto)] de lo que se traduce al inglés, en el orden en que
    aparece en el CV y sin repetidos. Quedan afuera a propósito: nombre,
    empresas/instituciones, skills (términos técnicos), URLs, email y teléfono."""
    out, seen = [], set()

    def add(section, text):
        if isinstance(text, str) and text.strip() and text not in seen:
            seen.add(text)
            out.append((section, text))

    add("Perfil", data.get("rol", ""))
    add("Perfil", (data.get("contacto") or {}).get("ubicacion", ""))
    add("Sobre mí", data.get("sobre_mi", ""))
    for e in data.get("experiencia", []):
        add("Experiencia", e.get("titulo", ""))
        add("Experiencia", e.get("lugar", ""))
        for b in e.get("bullets", []):
            add("Experiencia", b)
    for e in data.get("educacion", []):
        add("Educación", e.get("titulo", ""))
        add("Educación", e.get("lugar", ""))
    for c in data.get("cursos", []):
        add("Cursos", c.get("titulo", ""))
    for i in data.get("idiomas", []):
        add("Idiomas", i.get("idioma", ""))
        add("Idiomas", i.get("nivel", ""))
    return out


def _manual_translations(data):
    """Traducciones escritas a mano en la web (data["traducciones"], texto_es ->
    texto_en). Mandan sobre las automáticas; una vacía no cuenta."""
    return {es: en for es, en in (data.get("traducciones") or {}).items()
            if isinstance(en, str) and en.strip()}


def _translate_pending(texts):
    """Traduce y guarda en caché los textos que todavía no estén en caché.
    Devuelve (los_que_fallaron, último_error)."""
    from concurrent.futures import ThreadPoolExecutor

    with _translate_lock:
        cache = _load_translate_cache()
        pending = sorted({text for text in texts if text not in cache})
    if not pending:
        return [], None
    # En paralelo (4 a la vez): en serie, ~40 textos tardaban 20+ segundos.
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_translate_text, pending))
    ok = {text: res for text, (res, _) in zip(pending, results) if res is not None}
    missing = [text for text, (res, _) in zip(pending, results) if res is None]
    if ok:
        with _translate_lock:
            cache.update(ok)
            _save_translate_cache()
    last_err = next((err for _, err in results if err), None)
    if missing:
        print(f"[generar_cv] {len(missing)} texto(s) sin traducción automática ({last_err})")
    return missing, last_err


def translate_data(data, failed=None):
    """Traduce el CV es->en (requiere internet; ver la cadena de proveedores arriba).

    Orden de prioridad por texto: la traducción manual (data["traducciones"],
    se edita en la pestaña "Traducción" de la web), después el caché en disco
    (.translate_cache.json: un texto ya traducido no vuelve a pedirse, ni al
    reiniciar) y por último los proveedores.
    Si se pasa una lista en `failed`, se le agregan los textos que quedaron en
    español. Si quedaron TODOS en español levanta TranslateError (así la web
    avisa en vez de mostrar un "Resume" sin traducir)."""
    import copy

    d = copy.deepcopy(apply_version(data))
    manual = _manual_translations(d)
    texts = [text for _, text in translatable_texts(d)]
    missing, last_err = _translate_pending([text for text in texts if text not in manual])
    if missing and len(missing) == len(texts):
        raise TranslateError(f"ningún proveedor respondió ({last_err})")
    if failed is not None:
        failed.extend(missing)
    cache = _load_translate_cache()

    def t(text):
        if not isinstance(text, str) or not text.strip():
            return text
        return manual.get(text) or cache.get(text, text)

    def fecha(text):
        # Las fechas no pasan por el traductor (son "MM/AAAA"), pero sí la
        # palabra de "hasta hoy": "11/2024 - Presente" -> "11/2024 - Present".
        if not isinstance(text, str):
            return text
        return re.sub(r"\b(presente|actualidad|actual|hoy)\b", "Present", text, flags=re.IGNORECASE)

    contacto = d.get("contacto") or {}
    for key in ("rol", "sobre_mi"):
        if key in d:
            d[key] = t(d[key])
    if "ubicacion" in contacto:
        contacto["ubicacion"] = t(contacto["ubicacion"])
    for e in d.get("experiencia", []):
        e["titulo"] = t(e.get("titulo", ""))
        e["lugar"] = t(e.get("lugar", ""))
        e["bullets"] = [t(b) for b in e.get("bullets", [])]
        e["fecha"] = fecha(e.get("fecha", ""))
    for e in d.get("educacion", []):
        e["titulo"] = t(e.get("titulo", ""))
        e["lugar"] = t(e.get("lugar", ""))
        e["fecha"] = fecha(e.get("fecha", ""))
    for c in d.get("cursos", []):
        c["titulo"] = t(c.get("titulo", ""))
    for i in d.get("idiomas", []):
        i["idioma"] = t(i.get("idioma", ""))
        i["nivel"] = t(i.get("nivel", ""))
    d.pop("traducciones", None)
    return d


def translation_table(data):
    """Para la pestaña "Traducción": cada texto traducible con su traducción
    automática y la manual (si hay). Si los proveedores no responden no falla:
    devuelve auto=None y el error, así igual se puede traducir a mano."""
    d = apply_version(data)
    manual = _manual_translations(d)
    entries = translatable_texts(d)
    # También las que tienen traducción manual: así se ve la alternativa
    # automática (y "volver a la automática" no deja el campo vacío).
    missing, last_err = _translate_pending([text for _, text in entries])
    cache = _load_translate_cache()
    items = [{"seccion": section, "es": text, "auto": cache.get(text), "manual": manual.get(text, "")}
             for section, text in entries]
    # Solo es un problema si quedó algún texto sin ninguna de las dos.
    return items, (last_err if any(t not in manual for t in missing) else None)


def unused_translations(data):
    """Traducciones manuales de textos que ya no aparecen en ninguna versión
    del CV (se editó el texto en español): la web ofrece borrarlas."""
    manual = data.get("traducciones") or {}
    if not manual:
        return []
    used = set()
    for version in ["", *(data.get("versiones") or {})]:
        used.update(text for _, text in translatable_texts(apply_version(data, version)))
    return [es for es in manual if es not in used]


# ============================================================
# VERSIONES -- variantes del mismo CV (ej. "Backend", "Full-stack") que
# comparten experiencia/educación/cursos pero cambian rol, "Sobre mí" y
# habilidades, y pueden ocultar ítems puntuales.
#   data["versiones"] = {"Backend": {"rol": ..., "sobre_mi": ..., "habilidades": [...]}}
#   data["version_activa"] = "Backend"   ("" = la principal)
#   item["ocultar_en"] = ["Backend", ""]  (en qué versiones NO se muestra el ítem)
# ============================================================
_VERSIONED_FIELDS = ("rol", "sobre_mi", "habilidades", "habilidades_orden")
_ITEM_SECTIONS = ("experiencia", "educacion", "cursos", "idiomas", "webs")


def apply_version(data, version=None):
    """El CV tal como se ve en `version` (por default, la activa): pisa los
    campos propios de la versión y saca los ítems ocultos en ella. Devuelve
    una copia; aplicarla dos veces no cambia nada."""
    if data.get("_version_aplicada"):
        return data
    d = dict(data)  # copia superficial: solo se reemplazan claves, no se muta nada de adentro
    versiones = d.pop("versiones", None) or {}
    if version is None:
        version = d.get("version_activa") or ""
    if version not in versiones:
        version = ""
    if version:
        for key in _VERSIONED_FIELDS:
            if key in versiones[version]:
                d[key] = versiones[version][key]
    for section in _ITEM_SECTIONS:
        items = d.get(section)
        if isinstance(items, list):
            d[section] = [{k: v for k, v in item.items() if k != "ocultar_en"}
                          for item in items
                          if isinstance(item, dict) and version not in (item.get("ocultar_en") or [])]
    d["version_activa"] = version
    d["_version_aplicada"] = True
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


def export_filename(nombre, lang="es", version=""):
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
    # Con una versión activa: LucasBeronne-CV-Backend.pdf (para no pisar el general).
    version = re.sub(r"[^\w-]", "", (version or "").replace(" ", "-"))
    if version:
        stem += f"-{version}"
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


def render_idiomas(items):
    """Mismo formato que Cursos: el idioma resaltado y abajo nivel · institución."""
    html = []
    for i in items:
        detalle = " · ".join(escape(x.strip()) for x in (i.get("nivel"), i.get("institucion")) if (x or "").strip())
        html.append(f"""
        <div class="curso-item">
            <div class="curso-titulo">{escape(i.get('idioma', ''))}</div>
            <div class="curso-inst">{detalle}</div>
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
    data = apply_version(data)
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

    idiomas = [i for i in data.get("idiomas", []) if (i.get("idioma") or "").strip()]
    idiomas_block = ""
    if idiomas:
        idiomas_block = f"""
        <div class="section">
            <div class="section-title">{escape(labels.get('idiomas', 'Idiomas'))}</div>
            <div class="cursos-grid">{render_idiomas(idiomas)}</div>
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

    side_blocks = web_block + habilidades_block + educacion_block + idiomas_block + cursos_block
    main_blocks = sobre_mi_block + experiencia_block

    if layout == "una":
        body_html = f'<div class="stack">{sobre_mi_block}{experiencia_block}{habilidades_block}{educacion_block}{idiomas_block}{cursos_block}{web_block}</div>'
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

    # Metadatos del PDF (WeasyPrint y Chrome los toman de acá): título, autor,
    # descripción y palabras clave. Algunos ATS los leen, y el visor de PDF
    # muestra el título en vez de "CV-generado.pdf".
    nombre = (data.get("nombre") or "").strip()
    doc_title = f"{nombre} - {labels.get('doc', 'CV')}" if nombre else labels.get("doc", "CV")
    meta = (f'<title>{escape(doc_title)}</title>'
            f'<meta name="author" content="{escape(nombre, quote=True)}">'
            f'<meta name="description" content="{escape(data.get("rol") or "", quote=True)}">'
            f'<meta name="keywords" content="{escape(", ".join(data.get("habilidades") or []), quote=True)}">')

    return f"""
    <html lang="{escape(labels.get('lang', 'es'), quote=True)}">
    <head><meta charset="utf-8">{meta}<style>{css}</style></head>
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


# ============================================================
# EXPORTAR COMO TEXTO -- para pegar en LinkedIn o en formularios de
# postulación que no aceptan PDF. "txt" = texto plano, "md" = Markdown.
# ============================================================

def _link_parts(text):
    """(texto, url) de un campo que acepta URL o "[texto](url)"; url=None si no es link."""
    text = (text or "").strip()
    m = _MD_LINK_RE.match(text)
    if m:
        return m.group(1), m.group(2)
    if text.startswith(("http://", "https://")):
        return text, text
    return text, None


def build_text(data, labels=None, fmt="txt"):
    labels = labels or LABELS["es"]
    data = apply_version(data)
    md = fmt == "md"
    out = []

    def link(text):
        label, url = _link_parts(text)
        if not url:
            return label
        if label == url:
            return url
        return f"[{label}]({url})" if md else f"{label} ({url})"

    def heading(title):
        out.append("")
        out.append(f"## {title}" if md else title.upper())
        out.append("")

    def joined(*parts, sep=" | "):
        return sep.join(p.strip() for p in parts if (p or "").strip())

    nombre = (data.get("nombre") or "").strip()
    out.append(f"# {nombre}" if md else nombre.upper())
    if (data.get("rol") or "").strip():
        out.append(f"**{data['rol'].strip()}**" if md else data["rol"].strip())
    c = data.get("contacto") or {}
    contacto = joined(c.get("telefono"), c.get("email"), link(c.get("linkedin")), link(c.get("web")), c.get("ubicacion"))
    if contacto:
        out.append("")
        out.append(contacto)

    if (data.get("sobre_mi") or "").strip():
        heading(labels["sobre_mi"])
        out.append(data["sobre_mi"].strip())

    if data.get("experiencia"):
        heading(labels["experiencia"])
        for e in data["experiencia"]:
            titulo = joined(e.get("titulo"), e.get("empresa"), sep=" — ")
            out.append(f"### {titulo}" if md else titulo)
            meta = joined(e.get("fecha"), e.get("lugar"))
            if meta:
                out.append(f"*{meta}*" if md else meta)
            if md and e.get("bullets"):
                out.append("")
            out.extend(f"- {b.strip()}" for b in e.get("bullets", []) if b.strip())
            out.append("")
        out.pop()

    if data.get("educacion"):
        heading(labels["educacion"])
        for e in data["educacion"]:
            titulo = joined(e.get("titulo"), e.get("institucion"), sep=" — ")
            out.append(f"### {titulo}" if md else titulo)
            meta = joined(e.get("fecha"), e.get("lugar"))
            if meta:
                out.append(f"*{meta}*" if md else meta)
            out.append("")
        out.pop()

    idiomas = [i for i in data.get("idiomas", []) if (i.get("idioma") or "").strip()]
    if idiomas:
        heading(labels.get("idiomas", "Idiomas"))
        out.extend(f"- {joined(i.get('idioma'), i.get('nivel'), i.get('institucion'), sep=' — ')}" for i in idiomas)

    if data.get("cursos"):
        heading(labels["cursos"])
        out.extend(f"- {joined(c.get('titulo'), c.get('institucion'), sep=' — ')}" for c in data["cursos"])

    if data.get("habilidades"):
        heading(labels["habilidades"])
        out.append(", ".join(s.strip() for s in data["habilidades"] if s.strip()))

    webs = [w for w in data.get("webs", []) if (w.get("url") or "").strip()]
    if webs:
        heading(labels["web"])
        for w in webs:
            label, url = (w.get("label") or "").strip(), w["url"].strip()
            if md:
                out.append(f"- [{label or url}]({url})")
            else:
                out.append(f"- {label}: {url}" if label else f"- {url}")

    return "\n".join(out).strip() + "\n"


# ============================================================
# COMPARAR CON UN AVISO DE TRABAJO -- qué palabras clave del aviso aparecen
# en el CV y cuáles no (lo que suelen filtrar los ATS). Sin IA ni red: un
# vocabulario de términos técnicos con sinónimos ES/EN, más las palabras que
# más se repiten en el aviso.
# ============================================================

# "Nombre a mostrar|sinónimo|sinónimo..." -- los sinónimos se comparan
# normalizados (minúsculas, sin tildes, puntuación -> espacio).
_KEYWORDS = """
Python|Java|JavaScript|TypeScript|Node.js|nodejs|node js
React|reactjs|react js|Angular|angularjs|Vue|vuejs|vue js|Next.js|nextjs|next js|Svelte
.NET|dotnet|net core|net framework|ASP.NET|asp net|C#|csharp|C++|PHP|Laravel|Ruby|Rails|Golang|Kotlin|Swift|Scala|Rust
Django|Flask|FastAPI|Spring|spring boot|Express.js|expressjs|NestJS|nest js|Blazor|WPF|Entity Framework|entity framework core
HTML|html5|CSS|css3|Sass|scss|Tailwind|tailwindcss|Bootstrap|Redux|RxJS|jQuery|Vite|Webpack
SQL|SQL Server|mssql|sqlserver|PostgreSQL|postgres|MySQL|MariaDB|Oracle|PL/SQL|plsql|T-SQL|tsql|SQLite|NoSQL|MongoDB|mongo|Redis|DynamoDB|Cassandra|Elasticsearch|elastic search
Stored procedures|stored procedure|procedimientos almacenados
Docker|contenedores|containers|Kubernetes|k8s|Helm|OpenShift|Terraform|Ansible
AWS|amazon web services|Azure|Microsoft Azure|GCP|google cloud|Firebase|Heroku|Vercel|Serverless|lambda
Git|GitHub|GitLab|Bitbucket|Jenkins|GitHub Actions|Azure DevOps|CI/CD|ci cd|integracion continua|continuous integration|DevOps
Kafka|RabbitMQ|SQS|SNS|Microservicios|microservices|microservicio|microservice
API REST|rest api|rest apis|apis rest|restful|GraphQL|gRPC|SOAP|WebSockets|websocket|OAuth|oauth2|JWT|Swagger|OpenAPI
Testing|unit testing|pruebas unitarias|tests unitarios|unit tests|TDD|BDD|Jest|Jasmine|Karma|JUnit|xUnit|NUnit|pytest|Selenium|Cypress|Playwright|QA
Scrum|Agile|agil|agiles|metodologias agiles|Kanban|Jira|Confluence|Trello|Miro
SonarQube|sonar|Kibana|Grafana|Prometheus|Datadog|New Relic|Splunk|ELK
Linux|Bash|PowerShell|Windows Server|Nginx
Machine Learning|aprendizaje automatico|Inteligencia artificial|ia|ai|artificial intelligence|ia generativa|generative ai|genai|LLM|llms|OpenAI|Copilot|Prompt engineering
Power BI|powerbi|Excel|Tableau|ETL|Data Warehouse|Spark|Airflow|Pandas
Figma|UX|UI|Arquitectura de software|software architecture|Clean Architecture|arquitectura limpia|DDD|SOLID|patrones de diseno|design patterns
Inglés|ingles|english|Portugués|portugues|portuguese
Banca|banking|bancario|fintech|Comercio exterior|foreign trade|comex|B2B|Mobile|Android|iOS|React Native|Flutter
"""


def _norm(text):
    import unicodedata
    text = unicodedata.normalize("NFKD", (text or "").lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " " + re.sub(r"[^a-z0-9+#]+", " ", text).strip() + " "


def _keyword_groups():
    """[(nombre, [sinónimos normalizados])]. Cada línea de _KEYWORDS tiene
    varios grupos: un nombre "con mayúscula o símbolo" abre grupo nuevo y lo
    que sigue en minúscula son sus sinónimos."""
    groups = []
    for line in _KEYWORDS.strip().splitlines():
        for token in line.split("|"):
            token = token.strip()
            if not token:
                continue
            if token[0].isupper() or not token[0].isalpha() or not groups:
                groups.append((token, [_norm(token)]))
            else:
                groups[-1][1].append(_norm(token))
    return groups


_STOPWORDS = set("""
a al algo algun alguna algunos ante antes aqui asi aun bajo bien cada como con contra cual cuales cuando de del desde donde dos durante e el ella ellos en entre era es esa ese eso esta estas este esto estos fue ha hay hasta la las le les lo los mas me mi mismo muy mucho nada ni no nos nuestra nuestro nuestros nuestras o otra otro otros para pero poco por porque que quien se ser si sin sobre son su sus tambien tan te tener tiene tienen todo todos tu tus un una uno unos unas y ya
about above after again all also am an and any are as at be been being both but by can could did do does doing for from further had has have having he her here hers him his how if in into is it its itself just me more most my no nor not of off on once only or other our out over own same she should so some such than that the their them then there these they this those through to too under until up very was we were what when where which while who whom why will with would you your yours
experiencia experience anos years ano year conocimiento conocimientos knowledge buscamos busca looking seeking equipo team equipos teams trabajo work working trabajar empresa company companies requisitos requirements requisito requirement deseable deseables nice plus valorable responsabilidades responsibilities tareas funciones rol role puesto position oferta ofrecemos offer beneficios benefits remoto remote hibrido hybrid modalidad posicion candidato candidata candidate perfil profile manejo uso using use strong solid fuerte buen buena good excellent excelente minimo minimum least nivel level etc dia days clientes cliente client clients proyecto proyectos project projects desarrollo development desarrollar develop desarrollador desarrolladora developer developers persona personas people sera seran will join unite sumate parte part nuevo nuevos nuevas new
""".split())


_EN_HINTS = set("the and with of to for you we our are is in on will your have be as".split())
_ES_HINTS = set("el la los las de del con para que y en un una por es somos se al tu".split())


def looks_english(text):
    words = _norm(text).split()
    return sum(w in _EN_HINTS for w in words) > sum(w in _ES_HINTS for w in words)


def keyword_match(data, posting, lang_data=None):
    """Compara el aviso contra el CV. Devuelve un dict con los términos
    técnicos del aviso que el CV tiene (`encontradas`) y los que no
    (`faltantes`), un puntaje 0-100, y las palabras que más se repiten en el
    aviso fuera del vocabulario (`otras`, con si están o no en el CV).
    `lang_data` (opcional): el CV ya traducido, para matchear avisos en inglés."""
    cv_text = _norm(build_text(data))
    if lang_data is not None:
        cv_text += _norm(build_text(lang_data))
    posting_n = _norm(posting)

    encontradas, faltantes, covered = [], [], set()
    for name, aliases in _keyword_groups():
        if any(a in posting_n for a in aliases):
            (encontradas if any(a in cv_text for a in aliases) else faltantes).append(name)
            for a in aliases:
                covered.update(a.split())

    from collections import Counter
    words = [w for w in posting_n.split()
             if len(w) >= 4 and not w.isdigit() and w not in _STOPWORDS and w not in covered]
    otras = [{"palabra": w, "en_cv": f" {w} " in cv_text}
             for w, n in Counter(words).most_common(12) if n >= 2]

    total = len(encontradas) + len(faltantes)
    return {
        "encontradas": encontradas,
        "faltantes": faltantes,
        "puntaje": round(100 * len(encontradas) / total) if total else None,
        "otras": otras,
    }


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
        import pymupdf as fitz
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


def _set_pdf_metadata(pdf_path, data, labels):
    """Chrome solo toma el <title> como metadato; autor, asunto y palabras
    clave se escriben acá con pymupdf (WeasyPrint ya los toma de los <meta>)."""
    try:
        import pymupdf
    except ImportError:
        return
    data = apply_version(data)
    nombre = (data.get("nombre") or "").strip()
    doc = pymupdf.open(pdf_path)
    meta = dict(doc.metadata or {})
    meta.update({
        "author": nombre,
        "subject": data.get("rol") or "",
        "keywords": ", ".join(data.get("habilidades") or []),
        "title": f"{nombre} - {labels.get('doc', 'CV')}" if nombre else labels.get("doc", "CV"),
    })
    doc.set_metadata(meta)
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
        _set_pdf_metadata(output_path, data, labels)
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

    assert export_filename("Lucas Beronne", "es", "Back End") == "LucasBeronne-CV-Back-End.pdf"

    # Versiones: campos propios + ítems ocultos; aplicar dos veces no cambia nada.
    con_versiones = {
        "rol": "General", "habilidades": ["A"],
        "experiencia": [{"titulo": "X", "bullets": []}, {"titulo": "Y", "bullets": [], "ocultar_en": ["Backend"]}],
        "versiones": {"Backend": {"rol": "Backend dev", "habilidades": ["B"]}},
        "version_activa": "Backend",
    }
    v = apply_version(con_versiones)
    assert v["rol"] == "Backend dev" and v["habilidades"] == ["B"]
    assert [e["titulo"] for e in v["experiencia"]] == ["X"] and "versiones" not in v
    assert apply_version(v) is v
    principal = apply_version(con_versiones, "")
    assert principal["rol"] == "General" and len(principal["experiencia"]) == 2
    assert "ocultar_en" not in principal["experiencia"][1]
    assert con_versiones["experiencia"][1]["ocultar_en"] == ["Backend"]  # no muta el original
    assert apply_version(dict(con_versiones, version_activa="Borrada"))["rol"] == "General"
    assert "Backend dev" in build_html(con_versiones) and ">Y<" not in build_html(con_versiones)

    # Idiomas + metadatos del PDF.
    con_idioma = dict(minimo, nombre="Ana Paz", rol="Dev", habilidades=["Go"],
                      idiomas=[{"idioma": "Inglés", "nivel": "B2"}])
    html = build_html(con_idioma, LABELS["en"])
    assert "Languages" in html and "Inglés" in html and '<html lang="en">' in html
    assert "<title>Ana Paz - Resume</title>" in html and 'name="keywords" content="Go"' in html

    # Exportar como texto.
    txt = build_text(dict(con_idioma, contacto={"linkedin": "[mi perfil](https://x.com)"}), fmt="txt")
    assert txt.startswith("ANA PAZ\nDev") and "mi perfil (https://x.com)" in txt and "- b" in txt
    assert "| https://y.com" in build_text(dict(con_idioma, contacto={"email": "a", "web": "https://y.com"}), fmt="md")
    md = build_text(dict(con_idioma, contacto={"linkedin": "[mi perfil](https://x.com)"}), fmt="md")
    assert md.startswith("# Ana Paz") and "[mi perfil](https://x.com)" in md and "## Idiomas" in md

    # Comparar con un aviso: sinónimos ES/EN y palabras repetidas.
    cv_kw = {"habilidades": ["Node js", "SQL Server"], "sobre_mi": "Diseñé microservicios con IA.",
             "experiencia": [], "educacion": [], "cursos": []}
    res = keyword_match(cv_kw, "Buscamos dev con Node.js, microservices, AI, Docker y Docker Compose. "
                               "Kubernetes deseable. Observabilidad y observabilidad.")
    assert {"Node.js", "Microservicios", "Inteligencia artificial", "SQL"} - {"SQL"} <= set(res["encontradas"])
    assert {"Docker", "Kubernetes"} <= set(res["faltantes"]) and res["puntaje"] == 60
    assert {"palabra": "observabilidad", "en_cv": False} in res["otras"]
    assert looks_english("We are looking for a developer with experience in the cloud")
    assert not looks_english("Buscamos un desarrollador con experiencia en la nube")

    # Traducción sin red: cortes para MyMemory y la cadena de proveedores.
    largo = "Primera oración bastante larga. " * 20 + "\n\nSegundo párrafo."
    trozos = _split_for_limit(largo, _MYMEMORY_MAX_BYTES)
    assert "".join(trozos) == largo and all(len(t.encode()) <= _MYMEMORY_MAX_BYTES for t in trozos)
    assert _split_for_limit("corto", _MYMEMORY_MAX_BYTES) == ["corto"]
    respuesta = {"responseData": {"translatedText": "DELF - B2"}, "matches": [
        {"translation": "DELF - B2", "match": 0.93, "created-by": "MateCat"},
        {"translation": "Intermediate (B2)", "match": 0.85, "created-by": "MT!"}]}
    assert _mymemory_best(respuesta) == "Intermediate (B2)"
    respuesta["matches"][0]["match"] = 1
    assert _mymemory_best(respuesta) == "DELF - B2"  # exacta de memoria humana: se respeta

    global _translate_cache, _translate_providers
    real_providers, real_cache, real_save = _translate_providers, _translate_cache, _save_translate_cache
    try:
        def caido(text):
            raise _ProviderBlocked("HTTP 429")
        _translate_providers = lambda: [("caido", caido), ("ok", lambda text: "EN:" + text)]
        _translate_cache = {}
        globals()["_save_translate_cache"] = lambda: None
        _provider_paused_until.clear()
        falta = []
        en = translate_data(dict(minimo, traducciones={"C": "My course", "b": "  "}), falta)
        assert en["cursos"][0]["titulo"] == "My course" and "traducciones" not in en  # la manual manda
        assert en["experiencia"][0]["bullets"] == ["EN:b"]  # manual vacía = se usa la automática
        assert unused_translations(dict(minimo, traducciones={"C": "x", "viejo": "y"})) == ["viejo"]
        con_v = dict(minimo, traducciones={"Rol backend": "x"}, versiones={"B": {"rol": "Rol backend"}})
        assert unused_translations(con_v) == []  # se usa en otra versión, no en la activa
        tabla, error = translation_table(dict(minimo, traducciones={"C": "My course"}))
        assert error is None and {"seccion": "Cursos", "es": "C", "auto": "EN:C", "manual": "My course"} in tabla
        en = translate_data(dict(minimo, experiencia=[{"titulo": "T", "fecha": "01/2020 - Presente", "bullets": []}]), falta)
        assert en["experiencia"][0]["fecha"] == "01/2020 - Present"
        en = translate_data(minimo, falta)
        assert en["experiencia"][0]["bullets"] == ["EN:b"] and en["cursos"][0]["titulo"] == "EN:C" and not falta
        assert _provider_paused_until.get("caido")  # quedó en pausa, no se reintenta por texto

        _translate_providers = lambda: [("caido", caido)]
        _translate_cache = {}
        _provider_paused_until.clear()
        try:
            translate_data(minimo)
            raise AssertionError("debería fallar si ningún proveedor responde")
        except TranslateError:
            pass
        # ...salvo que lo que falta esté traducido a mano: no hace falta la red.
        manual_todo = {"T": "T-en", "b": "b-en", "C": "C-en"}
        assert translate_data(dict(minimo, traducciones=manual_todo))["cursos"][0]["titulo"] == "C-en"
        tabla, error = translation_table(minimo)
        assert error and all(item["auto"] is None for item in tabla)  # sin red igual se puede traducir a mano
    finally:
        _translate_providers, _translate_cache = real_providers, real_cache
        globals()["_save_translate_cache"] = real_save
        _provider_paused_until.clear()

    print("selfcheck ok")


def _write_text_exports(data, labels, suffix, args):
    for fmt in ("md", "txt"):
        if f"--{fmt}" in args:
            path = os.path.join(BASE_DIR, f"CV-generado{suffix}.{fmt}")
            with open(path, "w", encoding="utf-8") as f:
                f.write(build_text(data, labels, fmt))
            print(f"Texto generado: {path}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selfcheck" in args:
        _selfcheck()
        sys.exit()
    data = load_data()
    if "--cv-version" in args:  # python generar_cv.py --cv-version Backend
        i = args.index("--cv-version")
        if i + 1 >= len(args) or args[i + 1] not in (data.get("versiones") or {}):
            sys.exit(f"Versiones disponibles: {', '.join(data.get('versiones') or {}) or '(ninguna)'}")
        data["version_activa"] = args[i + 1]
    make_pdf(data, LABELS["es"], "CV-generado.pdf")
    _write_text_exports(data, LABELS["es"], "", args)
    if "--en" in args:
        failed = []
        try:
            translated = translate_data(data, failed)
        except TranslateError as err:
            sys.exit(f"No se pudo traducir el CV: {err}")
        make_pdf(translated, LABELS["en"], "CV-generado-en.pdf")
        _write_text_exports(translated, LABELS["en"], "-en", args)
        if failed:
            print(f"Aviso: {len(failed)} texto(s) quedaron en español en la versión en inglés:")
            for text in failed:
                print(f"  - {text[:70]}")
