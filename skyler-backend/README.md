
# Skyler Backend (DOCX Preview & Report)

Backend mínimo para usar como *Action* en tu GPT "Skyler v2.0".
Genera **preview** y **informe DOCX** versionado.

## Estructura
```
skyler-backend/
├─ app.py
├─ openapi.yaml
├─ requirements.txt
├─ .gitignore
└─ README.md
```

## 1) Requisitos locales
- Python 3.10+
- `pip install -r requirements.txt`

## 2) Variables de entorno
Crea una clave para proteger la API:
```
export API_KEY="pon_aqui_una_clave_larga"
export PORT=8000
```
En Windows (PowerShell):
```
$env:API_KEY="pon_aqui_una_clave_larga"
$env:PORT="8000"
```

## 3) Ejecutar local
```
python app.py
```
Se abrirá en: http://127.0.0.1:8000

## 4) Probar con cURL
**Preview:**
```
curl -X POST http://127.0.0.1:8000/v1/report/preview   -H "Content-Type: application/json"   -H "x-api-key: {"{"}API_KEY{"}"}"   -d '{"job_id":"demo-001","summary":"Resumen rápido","sections":["Hallazgos","Riesgos","Siguientes pasos"]}'
```

**Word Report:**
```
curl -X POST http://127.0.0.1:8000/v1/report/word   -H "Content-Type: application/json"   -H "x-api-key: {"{"}API_KEY{"}"}"   -d '{"job_id":"demo-001","color_tag":"verde","language":"es","title":"Informe de Accesos","sections":["Hallazgos","Riesgos","Recomendaciones"]}'
```
Descarga el enlace que devuelve el JSON (`download_url`).

## 5) Desplegar en Render (rápido)
1. Sube esta carpeta a GitHub como repo **público**.
2. Entra en [Render](https://render.com) → **New +** → **Web Service** → conecta tu repo.
3. Configura:
   - **Runtime**: Python 3.10+
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Environment** → **Add Environment Variable**:
     - `API_KEY` = *tu clave segura*
   - **Port**: Render detecta automáticamente (usamos 0.0.0.0:PORT).
4. Deploy. Obtendrás una URL, p. ej. `https://skyler-backend.onrender.com`.

## 6) Conectar Actions en tu GPT
1. Abre tu GPT → **Configure → Actions → Add action**.
2. Elige **Import from URL** y pega la URL **raw** del `openapi.yaml` en tu GitHub (por ejemplo: `https://raw.githubusercontent.com/TUUSUARIO/skyler-backend/main/openapi.yaml`).
3. En **Authentication**, selecciona **API Key** y define el header `x-api-key`.
4. Guarda. Prueba desde el GPT el comando `/informe_word`.

## 7) Notas
- Este backend acepta un **payload simple** con `job_id`, `color_tag`, `language`, `title`, `sections` y opcional `extras` (dict).
- El DOCX se guarda temporalmente y se sirve como descarga. En Render, para persistencia real, sube a un almacenamiento (S3, etc.).
