
import os
from flask import Flask, request, jsonify, send_from_directory, abort
from datetime import datetime
import pytz
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

API_KEY = os.getenv("API_KEY", "dev-key")  # cambia en producción
PORT = int(os.getenv("PORT", "8000"))

app = Flask(__name__)

# Carpeta para guardar reports
REPORT_DIR = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

def check_auth(req):
    key = req.headers.get("x-api-key", None)
    return key is not None and key == API_KEY

def madrid_now_iso():
    tz = pytz.timezone("Europe/Madrid")
    return datetime.now(tz).strftime("%Y-%m-%dT%H:%M:%S%z")

@app.get("/health")
def health():
    return {"ok": True, "time": madrid_now_iso()}

@app.post("/v1/report/preview")
def report_preview():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    data = request.get_json(silent=True) or {}
    job_id = data.get("job_id", "job-unknown")
    summary = data.get("summary", "Sin resumen")
    sections = data.get("sections", ["Hallazgos", "Riesgos", "Recomendaciones"])
    extras = data.get("extras", {})

    preview = {
        "job_id": job_id,
        "generated_at": madrid_now_iso(),
        "summary": summary,
        "sections": sections,
        "extras": extras,
    }
    return jsonify(preview), 200

def generate_docx(job_id: str, title: str, color_tag: str, language: str, sections, extras):
    # Nombre de versión simple
    timestamp = madrid_now_iso().replace(":", "").replace("+", "")
    version = f"v1-{timestamp}"

    # Crear documento
    doc = Document()

    # Portada
    h1 = doc.add_heading(title or "Informe Skyler", level=0)
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(f"JOB: {job_id} | Versión: {version}\n").bold = True
    meta.add_run(f"Etiqueta: {color_tag} | Idioma: {language}\n")
    meta.add_run(f"Generado: {madrid_now_iso()}")

    doc.add_page_break()

    # Secciones
    for sec in sections or []:
        doc.add_heading(sec, level=1)
        p = doc.add_paragraph("Contenido pendiente. ")
        p.add_run("Completa desde Skyler preview o pasa 'extras' con texto.")

    # Extras (texto libre)
    if isinstance(extras, dict):
        doc.add_heading("Anexos", level=1)
        for k, v in extras.items():
            doc.add_heading(str(k), level=2)
            doc.add_paragraph(str(v))

    # Guardar docx
    fname = f"{job_id}-{version}.docx"
    fpath = os.path.join(REPORT_DIR, fname)
    doc.save(fpath)
    return version, fpath, fname

@app.post("/v1/report/word")
def report_word():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    data = request.get_json(silent=True) or {}
    job_id = data.get("job_id", "job-unknown")
    color_tag = data.get("color_tag", "blanco")
    language = data.get("language", "es")
    title = data.get("title", "Informe de Accesos")
    sections = data.get("sections", ["Hallazgos", "Riesgos", "Recomendaciones"])
    extras = data.get("extras", {})

    version, fpath, fname = generate_docx(job_id, title, color_tag, language, sections, extras)
    download_url = f"/reports/{fname}"  # relativo; en producción usa URL absoluta

    result = {
        "job_id": job_id,
        "version": version,
        "download_url": download_url,
        "changelog": f"Informe generado con etiqueta={color_tag}, idioma={language}, secciones={sections}",
        "generated_at": madrid_now_iso(),
    }
    return jsonify(result), 200

@app.get("/reports/<path:filename>")
def serve_report(filename):
    if not os.path.isfile(os.path.join(REPORT_DIR, filename)):
        abort(404)
    return send_from_directory(REPORT_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
