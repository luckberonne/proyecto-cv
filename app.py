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
import os

from flask import Flask, jsonify, render_template, request, send_file, send_from_directory

import generar_cv as g

app = Flask(__name__)
ASSETS_DIR = os.path.join(g.BASE_DIR, "assets")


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
    return render_template("editor.html", data=g.load_data())


@app.get("/assets/<path:filename>")
def assets(filename):
    return send_from_directory(ASSETS_DIR, filename)


@app.post("/api/preview")
def preview():
    payload = request.get_json()
    lang = payload.get("lang", "es")
    data = payload["data"]
    try:
        if lang == "en":
            data = g.translate_data(data)
    except ImportError:
        return jsonify(error="Falta deep-translator: pip install deep-translator"), 500
    except Exception as e:
        return jsonify(error=f"No se pudo traducir: {e}"), 502
    return g.build_html(data, g.LABELS.get(lang, g.LABELS["es"]))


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
    try:
        if lang == "en":
            data = g.translate_data(data)
    except ImportError:
        return jsonify(error="Falta deep-translator: pip install deep-translator"), 500
    except Exception as e:
        return jsonify(error=f"No se pudo traducir: {e}"), 502

    filename = f"CV-generado{'-en' if lang == 'en' else ''}.pdf"
    try:
        path = g.make_pdf(data, g.LABELS[lang], filename)
    except RuntimeError as e:
        return jsonify(error=str(e)), 500
    return send_file(path, as_attachment=True, download_name=filename)


if __name__ == "__main__":
    app.run(debug=True)
