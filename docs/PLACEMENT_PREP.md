# TravelMate AI – Placement & Interview Preparation Guide

## 1. Resume-Ready Project Description
**TravelMate AI – Intelligent Travel Planning, ML Recommendation & RAG Platform** *(FastAPI, React, Tailwind CSS, PostgreSQL, Scikit-learn, RAG, AI Agents, Docker)*
Built an end-to-end AI travel management platform featuring trained ML models for destination recommendation, budget prediction, expense categorization, and anomaly detection, alongside a user-isolated RAG document assistant and an autonomous tool-calling travel planning agent.

### Five Strong Resume Bullet Points
1. **Engineered** a modular **FastAPI + SQLAlchemy** backend across **20 relational tables** with Argon2id hashing, JWT RBAC, Fernet document encryption, and sliding-window rate limiting.
2. **Trained & benchmarked** Scikit-learn models (**Gradient Boosting R² = 0.939**, **Random Forest R² = 0.933**, **KNN**, **K-Means**, **Isolation Forest**, and **TF-IDF Sentiment/Expense Classifiers**) with automated `.joblib` serialization and cold-start fallbacks.
3. **Built a user-isolated RAG pipeline** supporting PDF/DOCX/TXT ingestion, prompt-injection sanitization, overlapping chunking, hybrid TF-IDF + lexical reranking, and source-cited Q&A.
4. **Designed an Autonomous AI Travel Agent** executing controlled backend tools (intent parsing, Open-Meteo weather, Haversine TSP route optimization, budget verification) with human-in-the-loop approval before database persistence.
5. **Developed** a responsive **React + Tailwind CSS** dashboard with Leaflet maps, Chart.js analytics, group trip voting/splitting, and a **Pytest** automated test suite containerized via **Docker Compose**.

---

## 2. GitHub & LinkedIn Descriptions
- **GitHub Short Description:** `AI-powered travel planning & management platform with FastAPI, React, Scikit-learn ML models, Hybrid RAG, Autonomous AI Agent, and PostgreSQL.`
- **LinkedIn Post Summary:** Excited to share **TravelMate AI – Advanced Edition**, a full-stack AI travel manager combining ML (KNN, K-Means, Gradient Boosting, Isolation Forest), a secure RAG document assistant, an Autonomous AI Travel Agent, live weather/route optimization, and group trip collaboration.

---

## 3. 50 Technical Interview Questions & Answers

### Architecture & Backend (FastAPI / Database / Security)
1. **Why FastAPI over Flask/Django?** Async I/O support, automatic OpenAPI/Swagger docs, and strict Pydantic v2 request/response validation.
2. **How did you design the 20-table database?** Normalized relational schema using SQLAlchemy ORM with foreign keys, cascade deletes, unique constraints, and check constraints (e.g., positive budgets, valid safety scores).
3. **How do you handle SQLite locally vs PostgreSQL in production?** Via `DATABASE_URL` in Pydantic Settings; SQLite enables zero-config local runs while `docker-compose.yml` provisions `pgvector/pgvector:pg16`.
4. **How are passwords stored?** Using **Argon2id** (`argon2-cffi`), which is memory-hard and resistant to GPU/ASIC brute-force attacks.
5. **How does RBAC work?** JWT tokens embed `sub`, `email`, and `role`; `require_admin` dependency verifies `current_user.role == "admin"` and returns `403 Forbidden` otherwise.
6. **How are uploaded travel documents secured?** Validated for extension/size, encrypted at rest using **Fernet** symmetric encryption, and strictly filtered by `DocumentChunk.user_id == current_user.id`.
7. **How do you prevent RAG prompt injection?** `sanitize_untrusted_text()` scans extracted text for instruction-override patterns (e.g., "ignore previous instructions") and neutralizes them before chunk storage.
8. **How is rate limiting implemented?** In-memory sliding-window rate limiter per client IP (`SlidingWindowRateLimiter`) injected as an app-level FastAPI dependency.
9. **How do you prevent the LLM/Agent from hallucinating prices or weather?** The Autonomous Agent only uses controlled backend tool outputs (DB queries, ML predictions, Open-Meteo API) and tags data sources (`live_open_meteo` vs `sample_dataset`).
10. **What happens if a user changes their trip budget after generating an itinerary?** `POST /api/trips/{id}/regenerate` recalculates transport/stay/activity allocations while preserving all other preferences.

### Machine Learning (Scikit-learn)
11. **Why compare Linear Regression, Random Forest, and Gradient Boosting?** Linear Regression is a fast baseline (R² 0.8316) while tree ensembles capture non-linear interactions between days, travelers, and transport modes (Gradient Boosting R² 0.9391).
12. **How does the Destination Recommender work?** Combines standardized feature vectors (`avg_daily_cost`, `safety`, `popularity`, `ideal_days`, climate one-hot) using **KNN**, **Cosine Similarity**, **K-Means** clusters, and a **Hybrid** weighted score.
13. **How do you handle cold-start users?** Explicit request parameters (budget, days, category, climate) drive inference immediately without requiring prior user history.
14. **How does Review Sentiment Analysis work?** `TfidfVectorizer(ngram_range=(1, 2))` + `LogisticRegression` classifying reviews into positive/neutral/negative with probability confidence.
15. **How does Expense Auto-Categorization work?** TF-IDF + Logistic Regression trained on travel expense descriptions across 7 categories (`transportation`, `accommodation`, `food`, `activities`, `shopping`, `local_transport`, `emergency`).
16. **How does Unusual Expense Detection work?** `IsolationForest` trained on expense amounts and budget ratios, combined with a rule guard flagging single expenses >65% of total trip budget.
17. **Why serialize models with `joblib`?** Efficient binary persistence of NumPy arrays and Scikit-learn pipelines so FastAPI serves predictions in milliseconds without retraining per request.
18. **How do you evaluate regression models?** Using MAE, RMSE, and R² on a held-out 20% test split (`train_test_split`).
19. **How do you rank hotels?** Composite weighted score combining rating (35%), NLP sentiment score (25%), price value (20%), and proximity to city center (20%).
20. **How do you avoid data leakage?** `ColumnTransformer` (`StandardScaler` + `OneHotEncoder`) is inside a Scikit-learn `Pipeline` fitted only on `X_train`.

### RAG, AI Agent & Domain Logic
21. **Walk through your RAG pipeline.** Upload (PDF/DOCX/TXT) → `pypdf`/`python-docx` extraction → prompt-injection sanitization → overlapping chunking (500 chars, 80 overlap) → TF-IDF + lexical hybrid scoring → top-k citations.
22. **Why overlapping chunks?** Preserves context across chunk boundaries so sentences split at 500 characters remain retrievable.
23. **How does hybrid retrieval improve over pure keyword search?** Combines TF-IDF cosine similarity (0.7 weight) with exact token overlap (0.3 weight).
24. **How does multi-document comparison work?** Runs scoped retrieval per document ID on a shared aspect query and returns side-by-side highlights.
25. **What makes your AI Agent "autonomous" vs a simple chatbot?** It executes a multi-step tool pipeline (intent parse → DB lookup → weather API → transport/hotel selection → route-optimized itinerary → budget check → alternative finder) and requests user approval before persisting.
26. **How does route optimization work?** Nearest-Neighbor TSP using Haversine great-circle distance between attraction coordinates.
27. **How does Weather Intelligence adapt itineraries?** When Open-Meteo reports ≥60% rain probability, `generate_smart_itinerary` prioritizes `is_indoor=True` attractions (museums, workshops).
28. **How do you handle external API failures?** 4-second timeout + 15-minute TTL cache + transparent `estimated_seasonal_fallback` tagging.
29. **How does Group Expense Splitting work?** Divides `shared_budget_inr` by group member count and computes each member's `balance_due_inr = per_person_share - contribution_inr`.
30. **How does Receipt OCR parsing work?** Extracts merchant title, maximum currency amount, ISO date, and predicts expense category via ML.

### Frontend, Testing & Deployment (Q31–Q50)
31. **How is the React frontend structured?** Both a zero-build React 18 + Tailwind CDN SPA served by FastAPI at `/` and a modular Vite + React project in `frontend/`.
32. **How are charts and maps rendered?** Chart.js for expense category analytics and Leaflet + OpenStreetMap tiles for interactive destination maps.
33. **How do you manage auth state on the frontend?** JWT stored in `localStorage` and attached via `Authorization: Bearer <token>` header in the `API()` helper.
34. **What does the Pytest suite test?** Auth/RBAC, Argon2/Fernet/prompt-injection security, ML model metrics/inference, RAG user isolation, and end-to-end API flows.
35. **How do tests isolate the database?** `conftest.py` sets `DATABASE_URL` to a temporary SQLite file before importing the FastAPI app.
36. **How is the app containerized?** `Dockerfile.backend` (Python 3.12 + Uvicorn), `Dockerfile.frontend` (multi-stage Node build + Nginx), orchestrated with `docker-compose.yml` (PostgreSQL `pgvector` + Redis).
37. **How do smart alerts work?** `generate_smart_alerts_for_user` checks for >85% budget utilization and documents expiring within 30 days.
38. **How is multilingual support implemented?** Language selector (`en`, `kn`, `hi`, `ta`, `te`) stored on user profile and passed to Agent/Chatbot endpoints.
39. **How do you export itineraries and expenses?** Printable HTML itinerary export (`/api/trips/{id}/export`) and streaming CSV expense export (`/api/budget/expenses/{id}/export-csv`).
40. **What is `lifespan` in FastAPI?** Context manager replacing deprecated `on_event("startup")` to create tables, seed initial data, and warm up ML models cleanly.
41. **How do you handle CORS?** `CORSMiddleware` configured in `main.py`.
42. **What is a cold-start fallback in your ML service?** `ml_service.ensure_loaded()` automatically triggers `train_all_models()` if `.joblib` artifacts are missing.
43. **How do you validate file uploads?** Checks allowed extensions (`pdf`, `docx`, `txt`, `md`), non-empty payload, and `MAX_UPLOAD_SIZE_MB` limit (returning HTTP 413 if exceeded).
44. **How do you prevent unauthorized trip/expense access?** Every query filters by `Trip.user_id == current_user.id`.
45. **How does the Admin dashboard work?** Protected by `require_admin`, exposes system counts, ML evaluation metrics, and review moderation toggles.
46. **What was the hardest challenge?** Ensuring zero-hallucination AI planning under strict budget constraints—solved by deterministic backend budget verification and automatic free-walk swaps.
47. **How would you scale this to 100k users?** Move rate limiter to Redis, run Celery workers for async RAG indexing/alerts, and use `pgvector` HNSW indexes for embeddings.
48. **Why use Haversine instead of Euclidean distance for coordinates?** Earth is spherical; Haversine accurately computes great-circle km from latitude/longitude.
49. **What is the difference between `401` and `403` in your API?** `401 Unauthorized` means missing/invalid JWT; `403 Forbidden` means valid JWT but insufficient role/ownership.
50. **How do you demo this project in 3 minutes?** Login as demo user → Run Hybrid ML Recommendation → Run Autonomous Agent ("3-day Coorg within ₹8,000") & Approve → Upload policy doc & ask RAG → Show Analytics & Admin ML metrics.
