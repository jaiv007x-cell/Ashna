
# Chandelier Studio Full-Stack App

A hostable FastAPI + HTML/CSS/JS application for chandelier sketch upload, image upload, costing, design suggestions, and download workflows for 3ds Max / AutoCAD packs.

## Project structure
- backend/main.py - FastAPI backend and API endpoints
- frontend/chandelier-studio-app.html - frontend dashboard
- frontend/assets - reference images
- frontend/exports - bundled ZIP packs from earlier work
- data - generated JSON and CSV files

## Features
- Upload sketch or chandelier photos
- Analyze design inputs through backend endpoints
- Generate rule-based AI design ideas
- Calculate costing
- Export JSON spec and costing CSV
- Download previous render/model packs
- Host as a webpage with a Python backend

## Run locally
1. Python 3.11+
2. pip install -r requirements.txt
3. uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
4. Open http://127.0.0.1:8000

## Deploy
- Render (Blueprint): use `render.yaml` in this repo (includes `/api/health` check)
- Railway: use `railway.json` in this repo
- Fly.io: use `fly.toml` + `Dockerfile` in this repo
- VPS: run behind Nginx with systemd or Supervisor

## One-time setup on Windows
Install missing tools (PowerShell):

```powershell
npm install -g @railway/cli
winget install --id Fly-io.flyctl -e
winget install --id Git.Git -e
```

Then restart terminal and log in:

```powershell
railway login
fly auth login
```

## Deploy now
From project root:

### Render
1. Push this folder to a GitHub repo.
2. In Render dashboard: New + -> Blueprint -> select repo.
3. Render reads `render.yaml` and deploys automatically.

### Railway
```powershell
railway init
railway up
railway domain
```

### Fly.io
```powershell
fly launch --copy-config --no-deploy
fly deploy
fly status
```

If Fly says app name already exists, change `app` in `fly.toml` to a unique name and run `fly deploy` again.

## Post-deploy test checklist
Use your deployed base URL and verify:

- `GET /api/health` returns `{"status":"ok","app":"Chandelier Studio API"}`
- Open `/` and confirm UI loads
- Test one API call:
  - `POST /api/ideas`
  - JSON body: `{"style":"Luxury modern","material":"Brass"}`

## Notes
This is a full-stack starter app with backend APIs and static frontend assets.
For true production AI image-to-3D generation, add model inference services, persistent storage, user auth, and server-side geometry exporters.
