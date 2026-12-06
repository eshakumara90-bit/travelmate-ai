# TravelMate AI – Advanced Edition
**AI-Powered Intelligent Travel Planning, Personalization & Management Platform**

🌐 **Live Website:** https://travelmate-ai-3aq5.onrender.com  
📖 **Live API Docs (Swagger):** https://travelmate-ai-3aq5.onrender.com/docs  

[![Live](https://img.shields.io/badge/Live%20Demo-Render-success.svg)](https://travelmate-ai-3aq5.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML%20Engine-F7931E.svg)](https://scikit-learn.org/)
[![Tests](https://img.shields.io/badge/Pytest-15%20Passing-brightgreen.svg)](backend/tests/)

TravelMate AI is an industry-level, full-stack intelligent travel manager built with **FastAPI**, **React + Tailwind CSS**, **SQLAlchemy (PostgreSQL / SQLite)**, **Scikit-learn Machine Learning**, **Hybrid RAG (PDF/DOCX/TXT)**, an **Autonomous AI Travel Agent**, and **Real-Time Weather & Route Optimization**.

---

## 1. Key Highlights & All 18 Modules

| # | Module | Key Capabilities |
| :--- | :--- | :--- |
| 1 | **ML Destination Recommendation** | KNN, Cosine Similarity, K-Means (4 clusters) & Hybrid ranking across **64 places (18 Karnataka, 28 India, 18 World)** |
| 2 | **AI Trip Planner** | Multi-day itinerary generation, route optimization, budget-aware swaps & dynamic regeneration (`POST /api/trips/{id}/regenerate`) |
| 3 | **ML Budget Prediction** | Benchmarked Linear Regression, Random Forest & Gradient Boosting across 7 expense categories |
| 4 | **Smart Hotel & Room Ranking** | Content-based hotel scoring + NLP review sentiment + real-time room calculation (`ceil(members / 2) × nights`) |
| 5 | **Transportation Intelligence** | Universal **Location-to-Location** Bus, Train & Flight expense/duration model + 3 daily expenditure tiers (Budget, Standard, Comfort) |
| 6 | **RAG Travel Knowledge Assistant** | Encrypted PDF/DOCX/TXT upload, prompt-injection sanitizer, overlapping chunking, user-isolated hybrid retrieval & citations |
| 7 | **Autonomous AI Travel Agent** | Multi-step controlled tool-calling (origin, destination, members, rooms, hotels, Bus/Train/Flight, weather) with user approval before save |
| 8 | **AI Travel Chatbot** | Context-aware conversational assistant with tool calling & **🎙 Voice Command** input |
| 9 | **Real-Time Weather Intelligence** | Open-Meteo current weather, 5-day forecast, wind speed, rain alerts, **Best Time to Visit** & **Weekend Crowd Advisories** (e.g. Nandi Hills Sat/Sun rush) |
| 10 | **Route Optimization & Maps** | Nearest-neighbor TSP (Haversine) + interactive **Leaflet** maps with attraction markers & **Google Maps / Photos** links |
| 11 | **Travel Safety Assistant** | Emergency numbers (`112`, `108`, `1363`), nearby hospitals/pharmacies, safety notes & document checklist |
| 12 | **Travel Analytics Dashboard** | Real DB KPIs, Chart.js expense category distribution & **Trip History Budget Comparison** (Increased / Decreased) |
| 13 | **Collaborative Group Planning** | Group trips, invite codes, destination voting, per-person expense split & **WhatsApp Group Share Link** |
| 14 | **Smart Expense Manager** | ML auto-categorization (7 categories), **Isolation Forest** anomaly detection, Receipt OCR parser & CSV export |
| 15 | **Travel Document Vault** | Fernet-encrypted file storage, automatic expiry extraction & RAG search |
| 16 | **Multilingual Assistant** | English (`en`), Kannada (`kn`), Hindi (`hi`), Tamil (`ta`), Telugu (`te`) |
| 17 | **Notifications & Smart Alerts** | Budget overrun (>85%) & document expiry (<30 days) alerts |
| 18 | **Admin & Moderation Dashboard** | RBAC (`require_admin`), system stats, ML evaluation metrics & review moderation |

---

## 2. System Architecture

```mermaid
flowchart TB
    User["User (Web / Mobile Browser)"] --> React["React 18 + Tailwind CSS SPA"]
    React -->|REST + JWT| API["FastAPI Backend + Rate Limiter + RBAC"]
    API --> DB["PostgreSQL / SQLite (SQLAlchemy ORM - 20 Tables)"]
    API --> ML["ML Engine (KNN, K-Means, Gradient Boosting, Isolation Forest)"]
    API --> AI["AI & RAG Engine (Autonomous Agent, Chatbot, Hybrid RAG)"]
    API --> Ext["External APIs (Open-Meteo Weather, OpenStreetMap, Google Maps Links)"]
    API --> Sec["Security & Docs (Argon2id, Fernet Vault, OCR Parser, Smart Alerts)"]
```

---

## 3. Machine Learning Models & Benchmarks

Trained and evaluated in [train_models.py](backend/app/ml/train_models.py) with serialized `.joblib` artifacts:

| ML Task | Algorithm(s) | Evaluation Result |
| :--- | :--- | :--- |
| **Trip Budget Prediction** | Linear Regression vs Random Forest vs **Gradient Boosting** | `R² = 0.8316` / `0.9330` / **`0.9391`** |
| **Destination Recommendation** | KNN, Cosine Similarity, K-Means (4 clusters) & Hybrid | Real-time scaled feature matching |
| **Review Sentiment Analysis** | TF-IDF (1–2 ngrams) + Logistic Regression | `Accuracy = 1.00`, `F1 = 1.00` |
| **Expense Auto-Categorizer** | TF-IDF + Logistic Regression (7 categories) | `Accuracy = 1.00` |
| **Unusual Expense Detection** | Isolation Forest + Budget Ratio Guard | `contamination = 0.05` (300 samples) |

---

## 4. Quick Start (Local)

```bash
pip install -r requirements.txt
python -m backend.app.ml.train_models
python -m uvicorn backend.app.main:app --reload
```

- **Web Application:** http://127.0.0.1:8000
- **Swagger API Docs:** http://127.0.0.1:8000/docs

### Demo Accounts (1-Click Login Available on Website)
- **User:** `demo@travelmate.ai` / `Demo@123`
- **Admin:** `admin@travelmate.ai` / `Admin@123`

---

## 5. Automated Testing

```bash
python -m pytest -v
```
All **15 automated tests** pass across security (Argon2id, Fernet, prompt-injection sanitization, RBAC), ML inference, RAG user isolation, and end-to-end APIs.

---

## 6. Cloud & Docker Deployment

### Option A: 1-Click Cloud Deploy on Render (Public URL)
1. Go to https://dashboard.render.com → **New +** → **Blueprint**.
2. Connect **`eshakumara90-bit/travelmate-ai`**.
3. Render reads [render.yaml](render.yaml), provisions PostgreSQL + FastAPI + ML models, and publishes your public URL.

### Option B: Docker Compose (PostgreSQL `pgvector` + Redis + FastAPI + React)
```bash
docker compose up --build -d
```
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000

---

## 7. Project Documentation
- [Project Planning & Architecture](docs/PROJECT_PLAN.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Placement & Interview Preparation (Resume Bullets + 50 Q&A)](docs/PLACEMENT_PREP.md)
