# AI Resume Analyzer (Production Edition)

Beginner-friendly Flask + Machine Learning app that analyzes resume PDFs: **job category prediction**, **resume score**, **skill extraction**, **missing skill suggestions**, **job recommendations**, and **PDF report download**.

---

## Features

| Feature | Description |
|---------|-------------|
| Category prediction | TF-IDF + Logistic Regression (original feature) |
| Resume score | 0–100 quality score with letter grade |
| Skill extraction | Matches skills from `data/skills_by_category.json` |
| Missing skills | Suggests skills to add for the predicted role |
| Job recommendations | Top job titles from ML category scores |
| PDF report | Download full analysis via ReportLab |
| Secure uploads | Extension + PDF magic-byte validation |
| Logging | Console + rotating `logs/app.log` |
| API | Versioned REST under `/api/v1/` |
| Docker | `Dockerfile` + `docker-compose.yml` |
| Render | `render.yaml`, `Procfile`, health check |

---

## Project Structure

```
resume-analyzer-ml/
├── app/                          # Flask application package
│   ├── __init__.py               # create_app() factory
│   ├── config.py                 # Settings from environment variables
│   ├── errors.py                 # Global JSON error handlers
│   ├── api/
│   │   └── routes.py             # REST API (/api/v1/...)
│   ├── web/
│   │   └── routes.py             # UI + legacy POST /predict
│   ├── ml/
│   │   ├── loader.py             # Singleton model loader (fast)
│   │   └── predictor.py          # TF-IDF prediction logic
│   ├── services/
│   │   ├── analysis_service.py   # Full analysis pipeline
│   │   ├── skill_service.py      # Extract & missing skills
│   │   ├── score_service.py      # Resume score 0–100
│   │   ├── recommendation_service.py
│   │   └── report_service.py     # PDF report generation
│   └── utils/
│       ├── logger.py             # Logging setup
│       ├── text_cleaner.py       # Text normalization
│       ├── pdf_extractor.py      # PDF → text
│       └── file_validator.py     # Secure upload checks
├── data/
│   ├── skills_by_category.json   # Skills per job category
│   └── job_recommendations.json  # Job titles per category
├── dataset/
│   └── resume_data.csv           # Training data
├── models/                       # model.pkl, vectorizer.pkl (after train)
├── logs/                         # app.log (auto-created)
├── templates/                    # index.html (Jinja)
├── static/                       # CSS + JavaScript
├── train.py                      # Train ML model (beginner entry)
├── run.py                        # Dev server (recommended)
├── wsgi.py                       # Gunicorn entry (production)
├── app.py                        # Launcher → run.py (backward compatible)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── Procfile
├── runtime.txt
└── .env.example
```

### What each new file does

| File | Purpose |
|------|---------|
| `app/__init__.py` | Builds Flask app, loads ML once, registers blueprints |
| `app/config.py` | Reads `.env`: secret key, upload size, paths |
| `app/errors.py` | Returns consistent JSON errors (400, 413, 500) |
| `app/api/routes.py` | `GET /health`, `POST /analyze`, `POST /report/pdf` |
| `app/web/routes.py` | `GET /`, `POST /predict` (existing frontend) |
| `app/ml/loader.py` | Loads pickles once in memory (thread-safe) |
| `app/ml/predictor.py` | Category + confidence from resume text |
| `app/services/analysis_service.py` | Runs all analysis steps in order |
| `app/services/skill_service.py` | Finds skills & gaps in resume |
| `app/services/score_service.py` | Computes resume score breakdown |
| `app/services/recommendation_service.py` | Maps ML scores → job titles |
| `app/services/report_service.py` | Builds downloadable PDF |
| `app/utils/logger.py` | File + console logging |
| `app/utils/file_validator.py` | PDF extension + `%PDF` header check |
| `data/*.json` | Editable skill/job lists (no code changes needed) |
| `run.py` | `python run.py` for local dev |
| `wsgi.py` | `gunicorn wsgi:app` for production |
| `.env.example` | Template for environment variables |
| `Dockerfile` | Production container image |
| `docker-compose.yml` | One-command local Docker run |
| `render.yaml` | Optional Render blueprint |

---

## Quick Start (Local)

### 1. Python 3.9+ (3.11 recommended)

```powershell
cd resume-analyzer-ml
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install & configure

```powershell
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` if needed (`SECRET_KEY`, `MAX_UPLOAD_MB`, `LOG_LEVEL`).

### 3. Train model

```powershell
python train.py
```

Creates `models/model.pkl` and `models/vectorizer.pkl`.

### 4. Run app

```powershell
python run.py
```

Open: **http://127.0.0.1:5000**

---

## API Reference

### `GET /api/v1/health`

Health check (Render/Docker).

```json
{"status": "ok", "model_loaded": true, "version": "1.0.0"}
```

### `POST /api/v1/analyze`

Same as `/predict` — multipart form field `resume` (PDF).

### `POST /predict` (legacy)

Used by the web UI. Returns all fields:

```json
{
  "success": true,
  "category": "Data Science",
  "confidence": 82.5,
  "all_scores": {"Data Science": 82.5, "...": 10.2},
  "preview": "First 300 chars...",
  "resume_score": 76,
  "resume_grade": "B",
  "score_breakdown": {"ml_match": 82.5, "skill_coverage": 70, "...": 100},
  "skills_found": ["python", "pandas"],
  "missing_skills": ["tensorflow", "spark"],
  "job_recommendations": [
    {"title": "Data Scientist", "category": "Data Science", "match_percent": 82.5}
  ]
}
```

### `POST /api/v1/report/pdf`

Body: JSON from analyze response. Returns PDF file.

---

## Docker

```bash
docker compose up --build
```

App: **http://localhost:8000**  
Health: **http://localhost:8000/api/v1/health**

---

## Deploy on Render

1. Push to GitHub  
2. New **Web Service** → connect repo  
3. Settings:
   - **Build:** `pip install -r requirements.txt && python train.py`
   - **Start:** `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
   - **Health check path:** `/api/v1/health`
4. Add env vars: `FLASK_ENV=production`, `SECRET_KEY` (generated)

Or use `render.yaml` blueprint.

---

## GitHub

```bash
git init
git add .
git commit -m "Production AI Resume Analyzer"
git remote add origin https://github.com/YOUR_USER/ai-resume-analyzer.git
git push -u origin main
```

---

## Customize Skills & Jobs

Edit JSON files (no Python required):

- `data/skills_by_category.json` — add skills per category  
- `data/job_recommendations.json` — add job titles per category  

Restart the app after changes.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Model not loaded | Run `python train.py` |
| `import app` errors | Use `python run.py`, not conflicting modules |
| Empty PDF text | Use text-based PDF, not scanned images |
| Docker build slow | Normal on first build (trains model) |

---

## License

Educational / portfolio use.
