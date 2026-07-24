#!/usr/bin/env python3
"""
Interfaz web para generar_cv.py.

No hay lógica de CV acá: todo el render, orden de skills, traducción y
generación de PDF vive en generar_cv.py (build_html, sort_skills,
translate_data, make_pdf). Esta app solo sirve el formulario y llama a esas
funciones -- una sola fuente de verdad para las dos formas de generar el CV
(este servidor y `python generar_cv.py` por consola).

Requisitos: pip install flask deep-translator
Uso: python app.py   ->  abrí http://localhost:5000
"""
import base64
import hmac
import os
import uuid

from flask import Flask, jsonify, render_template, request, send_file, send_from_directory

import generar_cv as g

app = Flask(__name__)
ASSETS_DIR = os.path.join(g.BASE_DIR, "assets")

# Auth opcional: si publicás esto en internet, cualquiera con la URL puede
# editar/guardar tus datos (no hay login). Definiendo CV_USER y CV_PASS como
# variables de entorno se activa un login HTTP Basic para todo el sitio; si
# no están definidas, queda sin auth (igual que en local).
CV_USER = os.environ.get("CV_USER")
CV_PASS = os.environ.get("CV_PASS")


@app.before_request
def _require_auth():
    if not CV_USER or not CV_PASS:
        return None
    auth = request.authorization
    ok = (
        auth
        and hmac.compare_digest(auth.username, CV_USER)
        and hmac.compare_digest(auth.password, CV_PASS)
    )
    if not ok:
        return ("Autenticación requerida", 401, {"WWW-Authenticate": 'Basic realm="CV"'})


def _apply_lang(data, lang):
    """Traduce data si lang=='en'. Devuelve (data, None) o (None, (respuesta_json, status))."""
    if lang != "en":
        return data, None
    try:
        return g.translate_data(data), None
    except ImportError:
        return None, (jsonify(error="Falta deep-translator: pip install deep-translator"), 500)
    except Exception as e:
        return None, (jsonify(error=f"No se pudo traducir: {e}"), 502)


def _persist_photo(data):
    """Si 'foto' llegó como data: URL (subida desde el navegador), la baja a
    assets/foto.<ext> y deja la ruta relativa -- data.json no debe cargar binarios."""
    foto = data.get("foto") or ""
    if foto.startswith("data:"):
        header, b64 = foto.split(",", 1)
        ext = "png" if "image/png" in header else "jpg"
        rel_path = f"assets/foto.{ext}"
        os.makedirs(ASSETS_DIR, exist_ok=True)
        with open(os.path.join(g.BASE_DIR, rel_path), "wb") as f:
            f.write(base64.b64decode(b64))
        data["foto"] = rel_path
    return data


@app.get("/")
def index():
    templates = [(key, t["label"]) for key, t in g.TEMPLATES.items()]
    template_accents = {key: t["accent"] for key, t in g.TEMPLATES.items()}
    return render_template("editor.html", data=g.load_data(), templates=templates,
                            template_accents=template_accents)


@app.get("/assets/<path:filename>")
def assets(filename):
    return send_from_directory(ASSETS_DIR, filename)


@app.post("/api/preview")
def preview():
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data, err = _apply_lang(payload["data"], lang)
    if err:
        return err
    return g.build_html(data, g.LABELS.get(lang, g.LABELS["es"]))


@app.post("/api/preview-pages")
def preview_pages():
    """Igual que /api/preview pero para cuando el CV ocupa 2+ páginas: la vista
    HTML en vivo no puede mostrar el margen real de cada hoja (@page solo lo
    aplican los motores de impresión), así que acá se genera el PDF real
    (make_pdf, con sus márgenes correctos) y se manda cada página como imagen."""
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data, err = _apply_lang(payload["data"], lang)
    if err:
        return err

    tmp_name = f"_previewpages_{uuid.uuid4().hex}.pdf"
    tmp_path = os.path.join(g.BASE_DIR, tmp_name)
    try:
        import fitz
        g.make_pdf(data, g.LABELS.get(lang, g.LABELS["es"]), tmp_name)
        doc = fitz.open(tmp_path)
        pages = [base64.b64encode(page.get_pixmap(dpi=150).tobytes("png")).decode() for page in doc]
        doc.close()
    except ImportError:
        return jsonify(error="Falta pymupdf: pip install pymupdf"), 500
    except RuntimeError as e:
        return jsonify(error=str(e)), 500
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
    return jsonify(pages=pages)


@app.post("/api/save")
def save():
    data = _persist_photo(request.get_json()["data"])
    g.save_data(data)
    return jsonify(ok=True, foto=data.get("foto"))


@app.post("/api/export")
def export():
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data = _persist_photo(payload["data"])
    g.save_data(data)
    data, err = _apply_lang(data, lang)
    if err:
        return err

    # Archivo en disco: nombre fijo (gitignored). Lo que ve el usuario al
    # descargar es download_name, armado desde su nombre (LucasBeronne-CV.pdf).
    filename = f"CV-generado{'-en' if lang == 'en' else ''}.pdf"
    download = g.export_filename(payload["data"].get("nombre", ""), lang)
    try:
        path = g.make_pdf(data, g.LABELS[lang], filename)
    except RuntimeError as e:
        return jsonify(error=str(e)), 500
    return send_file(path, as_attachment=True, download_name=download)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
