# HELMO

[![CI](https://github.com/krupavani-29/HELMO/actions/workflows/ci.yml/badge.svg)](https://github.com/krupavani-29/HELMO/actions)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

HELMO — Real-time helmet detection & automated fines (Flask, YOLO, MongoDB)

End-to-end platform that ingests traffic videos, runs YOLO-based inference to
detect helmet violations and license plates, persists violations and citizen
profiles in MongoDB, and exposes REST APIs and demo frontend pages for
enforcement workflows.

## Key features
- Video upload endpoint with server-side validation and annotated output streaming
- YOLO-based helmet and plate detection + post-processing scripts
- MongoDB persistence for citizens, violations, fines, and notifications
- Demo frontend pages for officers and citizens in `Final Frontend File/HELMO_frontend`
- Automation scripts to batch-process videos and apply fines

## Tech stack
- Python, Flask, pymongo
- YOLO (model weights managed separately)
- FFmpeg for transcoding
- Static HTML/JS frontend (demo pages)

## Quickstart
1. Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements_backend.txt
```

3. Start the backend server:

```powershell
python server.py
```

4. (Optional) Serve frontend demo pages:

```powershell
cd "Final Frontend File/HELMO_frontend"
python -m http.server 8000
# then open http://127.0.0.1:8000 in a browser
```

5. Health check: `GET http://127.0.0.1:5000/api/health`

## Notes
- Large media and model files are excluded by `.gitignore`. Use Git LFS for models/videos if you need to store them in the repository.
- Remove or rotate any secrets before publishing (e.g., password/config scripts).

## Folder layout
- `server.py` — Flask backend and API endpoints
- `scripts/` — detection, processing, and DB utilities
- `Final Frontend File/HELMO_frontend/` — demo frontend pages
- `data/` — datasets, uploaded videos, and runs

## License
Add a license file if you want to open-source this project (e.g., MIT).