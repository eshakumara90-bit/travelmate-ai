# Deployment Guide – TravelMate AI

## Live Public Deployment (Active)
- **Public Website:** https://travelmate-ai-3aq5.onrender.com
- **Swagger API Docs:** https://travelmate-ai-3aq5.onrender.com/docs
- **Health Check:** https://travelmate-ai-3aq5.onrender.com/api/health

## Current Local Deployment (Active)
The FastAPI + React + Tailwind application is currently running locally at:
- **Web App:** http://127.0.0.1:8000
- **Swagger API Docs:** http://127.0.0.1:8000/docs

---

## Option 1: One-Click Cloud Deployment on Render (Recommended for Public URL)
A `render.yaml` Blueprint is included in the repository root.
1. Push `c:\my_projects\main project` to a GitHub repository.
2. Go to https://dashboard.render.com → **New +** → **Blueprint**.
3. Connect your GitHub repo. Render automatically provisions:
   - **Web Service (`travelmate-ai`)** running `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - **PostgreSQL Database (`travelmate-db`)** wired via `DATABASE_URL`
   - Auto-generated `JWT_SECRET_KEY`
4. Once deployed, your app is live at `https://travelmate-ai.onrender.com` (public URL).

---

## Option 2: Railway / Heroku / Fly.io
A `Procfile` is included:
```text
web: uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```
Connect your GitHub repository to Railway, add a PostgreSQL plugin, set `JWT_SECRET_KEY`, and deploy.

---

## Option 3: Docker Compose (PostgreSQL pgvector + Redis + FastAPI + React)
On any machine or cloud VM with Docker installed:
```bash
docker compose up --build -d
```
- **Frontend:** `http://<server-ip>:3000`
- **Backend API:** `http://<server-ip>:8000`
