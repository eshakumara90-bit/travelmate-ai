# TravelMate AI – Advanced Edition
**AI-Powered Intelligent Travel Planning, Personalization & Management Platform**

TravelMate AI is a production-structured full-stack application combining **FastAPI**, **React + Tailwind CSS**, **PostgreSQL/SQLite (SQLAlchemy ORM)**, **Scikit-learn Machine Learning**, **Hybrid RAG (PDF/DOCX/TXT)**, an **Autonomous AI Travel Agent**, and **Real-Time Weather & Route Optimization**.

---

## 1. Key Modules (All 18 Implemented)
1. **Intelligent Destination Recommendation Engine** — KNN, Cosine Similarity, K-Means Clustering & Hybrid ranking
2. **AI-Powered Complete Trip Planner** — Multi-day scheduling, budget-aware swaps, regeneration on budget/date change
3. **Intelligent Budget Prediction System** — Linear Regression vs Random Forest vs Gradient Boosting (7 categories)
4. **Smart Hotel & Accommodation Ranking** — Content-based scoring + NLP review sentiment
5. **Transportation Intelligence** — Bus, Train & Flight comparison by cost, duration & convenience
6. **RAG-Based Travel Knowledge Assistant** — Encrypted PDF/DOCX/TXT ingestion, chunking, hybrid retrieval, citations
7. **Autonomous AI Travel Agent** — Multi-step tool-calling planner with user approval before saving
8. **AI Travel Chatbot** — Context-aware conversational assistant with tool calling
9. **Real-Time Weather Intelligence** — Open-Meteo live forecast + indoor rain alternatives
10. **Intelligent Route Optimization** — Nearest-neighbor TSP (Haversine) + interactive Leaflet maps
11. **Travel Safety Assistant** — Emergency numbers, nearby hospitals/pharmacies, document checklist
12. **Travel Analytics Dashboard** — Real DB KPIs, category distribution, monthly trends (Chart.js)
13. **Collaborative Trip Planning** — Group trips, invite codes, destination voting, expense splitting
14. **Smart Travel Expense Manager** — ML auto-categorization, Isolation Forest anomaly detection, Receipt OCR, CSV export
15. **Travel Document Management** — Fernet-encrypted vault, expiry extraction, RAG search
16. **Multilingual AI Travel Assistant** — English, Kannada (`kn`), Hindi (`hi`), Tamil (`ta`), Telugu (`te`)
17. **Notifications & Smart Alerts** — Budget overrun & document expiry alerts
18. **Admin & Data Management Dashboard** — System stats, ML metrics, review moderation, RBAC

---

## 2. Quick Start (Local Zero-Config)

```bash
pip install -r requirements.txt
python -m backend.app.ml.train_models
uvicorn backend.app.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser for the interactive React + Tailwind UI, or **http://127.0.0.1:8000/docs** for Swagger API docs.

### Demo Credentials
- **User:** `demo@travelmate.ai` / `Demo@123`
- **Admin:** `admin@travelmate.ai` / `Admin@123`

---

## 3. Running Tests
```bash
python -m pytest -v
```

---

## 4. Docker Deployment (PostgreSQL + Redis + FastAPI + React)
```bash
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`

---

## 5. Documentation
- [Project Planning & Architecture](docs/PROJECT_PLAN.md)
- [Placement & Interview Preparation (50 Q&A + Resume Bullets)](docs/PLACEMENT_PREP.md)
