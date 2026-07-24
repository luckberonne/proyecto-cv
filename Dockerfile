FROM python:3.12-slim

# En Linux el PDF lo genera WeasyPrint (en Windows se usa el fallback
# Chrome/Edge). Estas libs del sistema son las que WeasyPrint necesita para
# renderizar; fonts-liberation provee 'Liberation Sans', la fuente base de las
# plantillas (sin ella el texto se vería con otra tipografía).
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz-subset0 \
        libjpeg62-turbo \
        shared-mime-info \
        fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# weasyprint no está en requirements.txt a propósito (en Windows local no
# instala sin GTK y rompería el pip install de ahí); acá sí se agrega.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt weasyprint

COPY . .

EXPOSE 5000

# gunicorn = servidor WSGI de producción (no el dev server de Flask). --timeout
# alto porque generar el PDF + traducir (EN, por red) puede tardar unos segundos.
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "--timeout", "120", "app:app"]
