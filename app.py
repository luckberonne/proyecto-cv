#!/usr/bin/env python3
"""
Interfaz web para generar_cv.py.

No hay lógica de CV acá: todo el render, orden de skills, traducción y
generación de PDF vive en generar_cv.py (build_html, sort_skills,
translate_data, make_pdf). Esta app solo sirve el formulario y llama a esas
funciones -- una sola fuente de verdad para las dos formas de generar el CV
(este servidor y `python generar_cv.py` por consola).

Requisitos: pip install flask pymupdf
Uso: python app.py   ->  abrí http://localhost:5000
"""
import base64
import hmac
import io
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
    """Traduce data si lang=='en'. Devuelve (data, faltantes, None) o
    (None, None, (respuesta_json, status)). `faltantes` = cuántos textos
    quedaron en español porque ningún proveedor los tradujo."""
    data = g.apply_version(data)  # la versión activa del CV (ver generar_cv.apply_version)
    if lang != "en":
        return data, 0, None
    failed = []
    try:
        return g.translate_data(data, failed), len(failed), None
    except g.TranslateError as e:
        return None, None, (jsonify(error=f"No se pudo traducir: {e}. Probá de nuevo en unos minutos."), 502)


def _labels(lang):
    return g.LABELS.get(lang, g.LABELS["es"])


def _mark_untranslated(response, missing):
    """El front lee este header para avisar que la traducción quedó incompleta."""
    response.headers["X-Untranslated"] = str(missing)
    return response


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
    data, missing, err = _apply_lang(payload["data"], lang)
    if err:
        return err
    html = g.build_html(data, _labels(lang))
    return _mark_untranslated(app.make_response(html), missing)


@app.post("/api/preview-pages")
def preview_pages():
    """Igual que /api/preview pero para cuando el CV ocupa 2+ páginas: la vista
    HTML en vivo no puede mostrar el margen real de cada hoja (@page solo lo
    aplican los motores de impresión), así que acá se genera el PDF real
    (make_pdf, con sus márgenes correctos) y se manda cada página como imagen."""
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data, missing, err = _apply_lang(payload["data"], lang)
    if err:
        return err

    tmp_name = f"_previewpages_{uuid.uuid4().hex}.pdf"
    tmp_path = os.path.join(g.BASE_DIR, tmp_name)
    try:
        import pymupdf as fitz
        g.make_pdf(data, _labels(lang), tmp_name)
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
    return _mark_untranslated(jsonify(pages=pages), missing)


@app.post("/api/export")
def export():
    # Exportar NO persiste nada: genera el PDF con los datos que llegan y listo.
    # Ningún endpoint escribe data.json -- "Guardar" en la web descarga un
    # archivo de config (del lado del cliente) y "Importar" lo vuelve a cargar,
    # así el data.json del servidor nunca se pisa.
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data, missing, err = _apply_lang(payload["data"], lang)
    if err:
        return err

    # Archivo en disco: nombre fijo (gitignored). Lo que ve el usuario al
    # descargar es download_name, armado desde su nombre (LucasBeronne-CV.pdf).
    # Nombre temporal único (como en preview-pages): con 2 workers de gunicorn,
    # dos exportaciones a la vez no se pisan el archivo.
    tmp_name = f"_export_{uuid.uuid4().hex}.pdf"
    download = g.export_filename(payload["data"].get("nombre", ""), lang, data.get("version_activa", ""))
    try:
        path = g.make_pdf(data, _labels(lang), tmp_name)
        with open(path, "rb") as f:
            pdf = io.BytesIO(f.read())
    except RuntimeError as e:
        return jsonify(error=str(e)), 500
    finally:
        try:
            os.remove(os.path.join(g.BASE_DIR, tmp_name))
        except OSError:
            pass
    return _mark_untranslated(send_file(pdf, mimetype="application/pdf", as_attachment=True,
                                        download_name=download), missing)


@app.post("/api/export-text")
def export_text():
    """El CV como texto plano (fmt=txt) o Markdown (fmt=md): para pegar en
    LinkedIn o en formularios de postulación que no aceptan PDF."""
    payload = request.get_json()
    lang = payload.get("lang", "es")
    fmt = "md" if payload.get("fmt") == "md" else "txt"
    data, missing, err = _apply_lang(payload["data"], lang)
    if err:
        return err
    text = g.build_text(data, _labels(lang), fmt)
    download = g.export_filename(payload["data"].get("nombre", ""), lang,
                                 data.get("version_activa", "")).replace(".pdf", f".{fmt}")
    res = app.response_class(text, mimetype="text/markdown" if fmt == "md" else "text/plain")
    res.headers["Content-Disposition"] = f'attachment; filename="{download}"'
    return _mark_untranslated(res, missing)


@app.post("/api/translations")
def translations():
    """Tabla de la pestaña Traducción: cada texto con su traducción automática
    y la manual. No falla si los traductores no responden (auto=null + error),
    para poder traducir a mano igual."""
    data = request.get_json()["data"]
    items, error = g.translation_table(data)
    return jsonify(items=items, error=error, sin_uso=g.unused_translations(data))


@app.post("/api/match")
def match():
    """Compara el CV con un aviso de trabajo pegado (ver keyword_match). Si el
    aviso parece estar en inglés y la traducción anda, compara también contra
    el CV traducido (así "microservices" matchea "Microservicios" y también
    frases que no están en el vocabulario)."""
    payload = request.get_json()
    data, aviso = payload["data"], payload.get("aviso", "")
    translated = None
    if g.looks_english(aviso):
        try:
            translated = g.translate_data(data)
        except g.TranslateError:
            pass
    return jsonify(g.keyword_match(data, aviso, translated))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    # Con `python app.py` (uso en desarrollo) recargar el template al vuelo aunque
    # no esté FLASK_DEBUG, así editar editor.html se ve al refrescar sin reiniciar.
    # En producción corre por gunicorn (importa `app`, no ejecuta este bloque),
    # donde el template se cachea una vez, que es lo correcto.
    app.config["TEMPLATES_AUTO_RELOAD"] = True
    app.run(host="0.0.0.0", port=port, debug=debug)
